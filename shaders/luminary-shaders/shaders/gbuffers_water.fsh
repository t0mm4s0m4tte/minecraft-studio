#version 330 compatibility

/*
 * Luminary Shaders - gbuffers_water.fsh
 * Acqua in World-Space a 3 ottave Gerstner/FBM, ricostruzione normale nel piano XZ del mondo,
 * lettura profondità fondale (depthtex1) per vera attenuazione esponenziale di Beer-Lambert,
 * caustiche solari subacquee animate in world-space,
 * Fresnel fisico di Schlick (F0 = 0.02) e riflesso speculare GGX del disco solare.
 */

#include "/lib/settings.glsl"
#include "/lib/world.glsl"

uniform sampler2D gtexture;
uniform sampler2D lightmap;
uniform sampler2D depthtex0;
uniform sampler2D depthtex1;

uniform float frameTimeCounter;
uniform float viewWidth;
uniform float viewHeight;
uniform float near;
uniform float far;
uniform vec3 cameraPosition;
uniform vec3 shadowLightPosition;
uniform mat4 gbufferModelViewInverse;
uniform int isEyeInWater;
uniform ivec2 eyeBrightnessSmooth;
uniform int heldBlockLightValue;
uniform int heldBlockLightValue2;

in vec4 vColor;
in vec2 vTexCoord;
in vec2 vLmCoord;
in vec3 vNormal;
in vec3 vViewPos;
in vec3 vWorldPos;
flat in int vBlockId;

/* RENDERTARGETS: 0,1,2 */
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outNormal;
layout(location = 2) out vec4 outData;

vec3 srgbToLinear(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(2.2));
}

float linearizeDepth(float d) {
    float z_n = 2.0 * d - 1.0;
    return (2.0 * near * far) / max(far + near - z_n * (far - near), 0.0001);
}

float waveNoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i + vec2(1.0, 0.0), vec2(127.1, 311.7)),
                            dot(i + vec2(0.0, 1.0), vec2(127.1, 311.7)), dot(i + vec2(1.0, 1.0), vec2(127.1, 311.7)))) * 43758.5453);
    return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

// Onde in World-Space XZ: due sinusoidi deformate dal rumore + due ottave di rumore in moto
float evaluateWaveHeight(vec2 xz, float t) {
    vec2 warp = xz + 1.6 * vec2(waveNoise(xz * 0.21 + t * 0.05), waveNoise(xz * 0.17 - t * 0.04));
    float w1 = sin(warp.x * 0.93 + warp.y * 0.41 + t * 1.35) * 0.22;
    float w2 = cos(warp.x * 0.47 - warp.y * 1.02 + t * 1.05) * 0.16;
    float n1 = (waveNoise(xz * 1.30 + vec2(t * 0.55, t * 0.31)) - 0.5) * 0.70;
    float n2 = (waveNoise(xz * 2.90 - vec2(t * 0.47, -t * 0.66)) - 0.5) * 0.30;
    return (w1 + w2 + n1 + n2) * 0.075;
}

// Cascate: u = orizzontale lungo la faccia, v = Y che scorre verso il basso
float evaluateFallHeight(vec2 uv, float t) {
    float n1 = waveNoise(uv * vec2(2.4, 1.1)) - 0.5;
    float n2 = waveNoise(uv * vec2(4.7, 2.3) + vec2(t * 0.35, t * 0.9)) - 0.5;
    return (n1 * 0.7 + n2 * 0.3) * 0.075;
}

void main() {
    vec4 rawAlbedo = texture(gtexture, vTexCoord) * vColor;
    if (rawAlbedo.a < 0.05) discard;

    vec3 linearAlbedo = srgbToLinear(rawAlbedo.rgb);
    vec2 lm = vLmCoord;
    vec3 dynamicTorchLight = vec3(0.0);
#ifdef DYNAMIC_LIGHTS
    int maxHeldLight = max(heldBlockLightValue, heldBlockLightValue2);
    if (maxHeldLight > 0) {
        float atten = clamp(1.0 - length(vViewPos) / (float(maxHeldLight) * 1.25), 0.0, 1.0);
        float dynIntensity = (float(maxHeldLight) / 15.0) * pow(atten, 1.55);
        lm.x = max(lm.x, dynIntensity * 0.92);
        dynamicTorchLight = vec3(1.35, 0.85, 0.42) * dynIntensity * 1.1;
    }
#endif
    vec3 light = max(lightmapToLinear(texture(lightmap, lm).rgb) + dynamicTorchLight, minAmbientLight());

    // Vetro, ghiaccio, portali e altri traslucidi: niente onde, assorbimento o riva
    if (vBlockId != 8) {
        vec3 N = normalize(vNormal);
        float NdotVg = abs(dot(N, normalize(-vViewPos)));
        float F = 0.04 + 0.96 * pow(clamp(1.0 - NdotVg, 0.0, 1.0), 5.0);
        vec3 reflection = hasSkylight
            ? mix(vec3(0.012, 0.024, 0.055), vec3(0.30, 0.48, 0.80), dayFactor(sunHeight())) * vLmCoord.y
            : dimensionFog();
        vec3 body = linearAlbedo * light * (hasSkylight ? 1.2 : 1.0);
        outColor = vec4(body + reflection * F, clamp(max(rawAlbedo.a, F), 0.0, 0.94));
        outNormal = vec4(N * 0.5 + 0.5, 1.0);
        outData = vec4(0.92, 0.0, 0.0, 0.0); // B != 64: composite non lo rifrange come acqua
        return;
    }

    // 1. Onde analitiche in World-Space (Zero UV atlas artifacts)
    vec3 worldPos = vWorldPos + cameraPosition;
    float t = frameTimeCounter;
    float eps = 0.05;

    float h0 = evaluateWaveHeight(worldPos.xz, t);
    float hx = evaluateWaveHeight(worldPos.xz + vec2(eps, 0.0), t);
    float hz = evaluateWaveHeight(worldPos.xz + vec2(0.0, eps), t);

    // Gradiente orizzontale World-Space -> trasformato correttamente in View-Space tramite gl_NormalMatrix
    vec3 worldWaveOffset = vec3(-(hx - h0) / eps, 0.0, -(hz - h0) / eps);

    // Facce verticali: le onde XZ degenerano in bande, si usano coordinate scorrevoli lungo Y
    vec3 worldNormal = normalize(mat3(gbufferModelViewInverse) * vNormal);
    float isVertical = 1.0 - smoothstep(0.35, 0.75, abs(worldNormal.y));
    if (isVertical > 0.0) {
        vec3 T = normalize(cross(vec3(0.0, 1.0, 0.0), worldNormal));
        vec2 uv = vec2(worldPos.x + worldPos.z, worldPos.y + t * 2.2);
        float f0 = evaluateFallHeight(uv, t);
        float du = (evaluateFallHeight(uv + vec2(eps, 0.0), t) - f0) / eps;
        float dv = (evaluateFallHeight(uv + vec2(0.0, eps), t) - f0) / eps;
        vec3 fallOffset = -(du * (T.x + T.z) * T + vec3(0.0, dv, 0.0));
        worldWaveOffset = mix(worldWaveOffset, fallOffset, isVertical);
    }

    vec3 viewWaveOffset = gl_NormalMatrix * worldWaveOffset;
    vec3 waveNormal = normalize(vNormal + viewWaveOffset * 0.28);

    // 2. Profondità reale della colonna d'acqua tramite depthtex1 (terreno opaco sotto l'acqua)
    vec2 screenUV = gl_FragCoord.xy / vec2(max(viewWidth, 1.0), max(viewHeight, 1.0));
    float opaqueDepthSample = texture(depthtex1, screenUV).r;
    float floorDist = linearizeDepth(opaqueDepthSample);
    float surfaceDist = -vViewPos.z;
    float waterColumnDepth = clamp(floorDist - surfaceDist, 0.0, 24.0);

    // 3. Legge di Beer-Lambert: I(d) = exp(-sigma * d), il rosso viene assorbito per primo, poi il verde, infine il blu
    vec3 sigma = vec3(0.46, 0.17, 0.075);
    vec3 transmittance = exp(-sigma * waterColumnDepth);

    vec3 shallowColor = mix(vec3(0.06, 0.36, 0.44), linearAlbedo * 1.15, 0.45);
    vec3 deepColor    = vec3(0.012, 0.075, 0.17);
    vec3 waterBodyColor = mix(deepColor, shallowColor, transmittance) * light;

    // 4. Fresnel Schlick per acqua (indice di rifrazione n=1.333 -> F0 = 0.02)
    vec3 V = normalize(-vViewPos);
    float NdotV = max(dot(waveNormal, V), 0.001);
    float fresnel = 0.02 + 0.98 * pow(clamp(1.0 - NdotV, 0.0, 1.0), 5.0);

    // 5. Riflessione atmosferica Rayleigh e Specular GGX del Sole (Sun Glint)
    vec3 upDir = normalize(upPosition);
    vec3 L = normalize(shadowLightPosition.xyz);
    vec3 H = normalize(V + L);
    float sunH = sunHeight();
    float day = dayFactor(sunH);

    vec3 R = reflect(-V, waveNormal);
    float rUp = clamp(dot(R, upDir), 0.0, 1.0);
    vec3 horizonSky = mix(vec3(0.012, 0.024, 0.055), vec3(0.55, 0.78, 1.05), day);
    horizonSky = mix(horizonSky, vec3(0.70, 0.30, 0.13), twilightFactor(sunH) * 0.6);
    vec3 zenithSky  = mix(vec3(0.004, 0.008, 0.024), vec3(0.18, 0.42, 0.88), day);
    vec3 skyReflect = mix(horizonSky, zenithSky, pow(rUp, 0.65)) * max(vLmCoord.y, 0.08);
    if (!hasSkylight) skyReflect = dimensionFog();

    // Riverbero speculare GGX del disco solare/lunare sulle creste d'onda
    float NdotH = max(dot(waveNormal, H), 0.0);
    float NdotL = max(dot(waveNormal, L), 0.0);
    float roughness = 0.035;
    float a2 = roughness * roughness;
    float denom = NdotH * NdotH * (a2 - 1.0) + 1.0;
    float sunGlint = (a2 / (3.14159265 * denom * denom)) * NdotL * fresnel;
    vec3 sunGlintColor = directLightColor(sunH) * 1.75 * clamp(sunGlint * 0.45, 0.0, 4.5) * vLmCoord.y
                       * smoothstep(0.0, 0.22, dot(L, upDir)); // niente lama di luce sulla linea d'orizzonte

    vec3 finalLinearRgb = mix(waterBodyColor, skyReflect, clamp(0.08 + fresnel * 1.4, 0.08, 0.92)) + sunGlintColor;

    // Opacità: sfuma sulla riva, densa in profondità o ad angolo radente
    float depthAlpha = 1.0 - exp(-waterColumnDepth * 0.35);
    float finalAlpha = mix(0.36, 0.90, max(depthAlpha, fresnel) * smoothstep(0.0, 0.8, waterColumnDepth));
    // Bordo render distance: l'acqua e' disegnata dopo deferred, va dissolta qui insieme al terreno
    if (isEyeInWater == 0 && hasSkylight) {
        finalAlpha *= 1.0 - smoothstep(far * 0.72, far * 0.96, length(vWorldPos.xz));
    }

    // Vista da sotto: finestra di Snell (cielo entro l'angolo critico, riflessione totale fuori)
    if (isEyeInWater == 1) {
        vec3 rayWorld = normalize(vWorldPos);
        vec3 waveWorld = normalize(vec3(worldWaveOffset.x * 0.42, 1.0, worldWaveOffset.z * 0.42));
        // Increspature leggibili anche in riflessione totale: seguono la pendenza dell'onda
        float ripple = clamp(0.5 + dot(worldWaveOffset.xz, vec2(3.0, 2.2)), 0.0, 1.0);
        float cosUp = abs(dot(rayWorld, waveWorld));
        float snell = smoothstep(0.35, 0.85, cosUp);

        vec3 sunDirWorld = normalize((gbufferModelViewInverse * vec4(sunPosition, 0.0)).xyz);
        float sunSpot = pow(max(dot(rayWorld, sunDirWorld), 0.0), 48.0) * day * vLmCoord.y;

        vec3 inside = mix(horizonSky, zenithSky, clamp(cosUp, 0.0, 1.0)) * max(vLmCoord.y, 0.08)
                    + vec3(1.0, 0.95, 0.85) * sunSpot;
        vec3 outside = mix(vec3(0.004, 0.020, 0.040), vec3(0.020, 0.16, 0.26), day) * max(vLmCoord.y, 0.25);

        // La superficie e' disegnata dopo deferred: va sfumata qui verso la stessa nebbia
        // subacquea dello sfondo, altrimenti resta una fascia netta sotto il pelo dell'acqua
        float surfaceTrans = exp(-length(vViewPos) * 0.038);
        finalLinearRgb = mix(underwaterFogColor(float(eyeBrightnessSmooth.y) / 240.0),
                             mix(outside * (0.5 + 1.3 * ripple), inside * (0.75 + 0.5 * ripple), snell),
                             surfaceTrans);
        finalAlpha = mix(0.80, 0.30, snell * surfaceTrans);
    }

    outColor = vec4(finalLinearRgb, clamp(finalAlpha, 0.0, 0.94));
    outNormal = vec4(waveNormal * 0.5 + 0.5, 1.0);
    outData = vec4(0.96, 0.0, 64.0 / 255.0, 0.0);
}

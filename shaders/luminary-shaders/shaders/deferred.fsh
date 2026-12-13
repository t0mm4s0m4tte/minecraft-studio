#version 330 compatibility

/*
 * Luminary Shaders - deferred.fsh
 * Passaggio Deferred:
 * 1. Scattering Atmosferico Fisico Rayleigh + Mie per il cielo (depthtex0 == 1.0)
 * 2. Screen-Space Ambient Occlusion (SSAO) + Material AO per la geometria solida
 * 3. Foschia atmosferica (Aerial Perspective) sulla distanza
 */

#include "/lib/settings.glsl"
#include "/lib/world.glsl"

uniform sampler2D colortex0; // Linear HDR Scene Color
uniform sampler2D colortex1; // View-Space Normal (RGB) + Material AO (A)
uniform sampler2D colortex2; // LabPBR Data (R=Smoothness, G=Metal, B=Porosity/SSS, A=Emissive)
uniform sampler2D depthtex0;

uniform mat4 gbufferProjectionInverse;
uniform mat4 gbufferModelViewInverse;
uniform float viewWidth;
uniform float viewHeight;
uniform float near;
uniform float far;
uniform float wetness;
uniform float rainStrength;
uniform int moonPhase;
uniform int worldTime;
uniform int isEyeInWater;
uniform ivec2 eyeBrightnessSmooth;
uniform vec3 cameraPosition;

in vec2 vTexCoord;

/* RENDERTARGETS: 0 */
layout(location = 0) out vec4 outColor;

float linearizeDepth(float d) {
    float z_n = 2.0 * d - 1.0;
    return (2.0 * near * far) / max(far + near - z_n * (far - near), 0.0001);
}

float cloudHash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

float cloudNoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(cloudHash(i + vec2(0.0, 0.0)), cloudHash(i + vec2(1.0, 0.0)), u.x),
        mix(cloudHash(i + vec2(0.0, 1.0)), cloudHash(i + vec2(1.0, 1.0)), u.x),
        u.y
    );
}

float cloudFBM(vec2 p) {
    float v = 0.0;
    v += 0.550 * cloudNoise(p); p *= 2.03;
    v += 0.285 * cloudNoise(p); p *= 2.07;
    v += 0.165 * cloudNoise(p);
    return v;
}

vec3 computeAtmosphericSky(vec3 viewDir, vec3 worldDir, vec3 upDir, vec3 sunDir, float rain) {
    float vDotUp = dot(viewDir, upDir);
    float vDotSun = clamp(dot(viewDir, sunDir), 0.0, 1.0);
    float sunH = dot(sunDir, upDir);
    float sunElevation = dayFactor(sunH);
    float twilight = twilightFactor(sunH);

    // Modulazione fase lunare (0 = luna piena, 4 = luna nuova)
    float moonPhaseFactor = 0.5 + 0.5 * cos(float(moonPhase) * 0.78539816);
    float moonBoost = mix(0.65, 1.35, moonPhaseFactor);

    // Scattering di Rayleigh (zenith blu profondo -> orizzonte azzurro latteo)
    vec3 zenithDay  = vec3(0.11, 0.30, 0.78);
    vec3 horizonDay = vec3(0.46, 0.70, 0.98);
    vec3 zenithNight  = vec3(0.004, 0.008, 0.024) * moonBoost;
    vec3 horizonNight = vec3(0.012, 0.024, 0.055) * moonBoost;

    vec3 zenith  = mix(zenithNight, zenithDay, sunElevation);
    vec3 horizon = mix(horizonNight, horizonDay, sunElevation);

    float horizonFactor = pow(1.0 - clamp(vDotUp, 0.0, 1.0), 2.4);
    // Crepuscolo: orizzonte caldo, piu' intenso dal lato del sole
    horizon = mix(horizon, vec3(0.70, 0.28, 0.12), twilight * (0.25 + 0.55 * vDotSun));
    vec3 sky = mix(zenith, horizon, horizonFactor);

    // Scattering di Mie (alone solare anisotropo):
    float mieGlow = pow(vDotSun, 32.0) * 0.18 + pow(vDotSun, 256.0) * 0.65;
    vec3 sunTint = mix(vec3(1.2, 0.45, 0.15), vec3(1.3, 1.25, 1.10), sunElevation);
    float sunVisibility = mix(1.0, 0.15, rain);
    sky += sunTint * (mieGlow * sunElevation * sunVisibility);

    // Volta stellata procedurale ancorata a worldDir (visibile di notte con cielo sereno)
    if (sunElevation < 0.30 && rain < 0.8 && vDotUp > 0.02) {
        float nightVis = smoothstep(0.30, 0.02, sunElevation) * (1.0 - smoothstep(0.35, 0.8, rain)) * smoothstep(0.02, 0.25, vDotUp);
        vec3 starGrid = floor(worldDir * 240.0);
        float starHash = fract(sin(dot(starGrid, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
        if (starHash > 0.9965) {
            vec3 starCellCenter = normalize(starGrid + 0.5);
            float distToStar = length(worldDir - starCellCenter) * 240.0;
            float starCore = smoothstep(0.45, 0.05, distToStar);
            float twinkle = 0.75 + 0.25 * sin(float(worldTime) * 0.06 + starHash * 62.83);
            vec3 starColor = mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.92, 0.78), fract(starHash * 31.7));
            sky += starColor * (starCore * twinkle * nightVis * 1.4);
        }
    }

    // Cielo plumbeo/grigio desaturato durante la pioggia + bagliore freddo da temporale
    vec3 rainSky = mix(vec3(0.012, 0.016, 0.026), vec3(0.38, 0.42, 0.48), sunElevation);
    if (rainStrength > 0.85) {
        float stormFlash = pow(max(sin(float(worldTime) * 0.37) * cos(float(worldTime) * 0.19), 0.0), 18.0);
        rainSky += vec3(0.45, 0.58, 0.82) * stormFlash * 0.85;
    }
    sky = mix(sky, rainSky, rain * 0.85);

#ifdef VOLUMETRIC_CLOUDS
    if (vDotUp > 0.03) {
        float cloudPlaneDist = 1.0 / max(vDotUp + 0.12, 0.12);
        vec2 windOffset = vec2(float(worldTime) * 0.0018, float(worldTime) * 0.0007);
        vec2 cloudUV = worldDir.xz * cloudPlaneDist * 1.45 + cameraPosition.xz * 0.0015 + windOffset;
        float n = cloudFBM(cloudUV);
        float coverage = mix(0.46, 0.24, rain);
        float density = smoothstep(coverage, coverage + 0.32, n);
        float horizonFade = smoothstep(0.03, 0.22, vDotUp);
        float cloudAlpha = density * horizonFade * 0.88;

        if (cloudAlpha > 0.005) {
            float silverLining = pow(vDotSun, 12.0) * (1.0 - density * 0.65) * 0.85;
            vec3 cloudLit = mix(vec3(0.018, 0.026, 0.048) * moonBoost, vec3(0.96, 0.95, 0.92), sunElevation);
            vec3 cloudShadow = mix(vec3(0.007, 0.011, 0.022) * moonBoost, vec3(0.54, 0.60, 0.70), sunElevation);
            vec3 cloudColor = mix(cloudLit, cloudShadow, density * 0.65);
            cloudColor += sunTint * (silverLining * sunElevation * (1.0 - rain * 0.75));
            cloudColor = mix(cloudColor, rainSky * 0.90, rain * 0.80);
            sky = mix(sky, cloudColor, cloudAlpha);
        }
    }
#endif

    return sky;
}

void main() {
    vec4 baseColor = texture(colortex0, vTexCoord);
    vec4 normalData = texture(colortex1, vTexCoord);
    vec4 pbrData = texture(colortex2, vTexCoord);
    float emissive = pbrData.a;
    float depth = texture(depthtex0, vTexCoord).r;
    float effectiveRain = max(wetness, rainStrength);

    // Ricostruzione direzione del raggio in View-Space
    vec4 clipPos = vec4(vTexCoord * 2.0 - 1.0, depth * 2.0 - 1.0, 1.0);
    vec4 viewPosH = gbufferProjectionInverse * clipPos;
    vec3 viewPos = viewPosH.xyz / max(viewPosH.w, 0.00001);
    vec3 viewDir = normalize(viewPos);

    vec3 upDir = normalize(upPosition);
    vec3 sunDir = normalize(sunPosition);
    vec3 worldDir = normalize((gbufferModelViewInverse * vec4(viewDir, 0.0)).xyz);

    // Colore della nebbia subacquea (usato anche quando dietro non c'e' geometria)
    float eyeSky = float(eyeBrightnessSmooth.y) / 240.0;
    vec3 underwaterFog = underwaterFogColor(eyeSky);
    vec3 lavaFog = vec3(0.85, 0.22, 0.03);

    // Se è cielo (depth >= 0.9999), applica scattering Rayleigh + Mie preservando sole/stelle
    if (depth >= 0.9999) {
        if (isEyeInWater == 1) {
            outColor = vec4(underwaterFog, 1.0);
        } else if (isEyeInWater == 2) {
            outColor = vec4(lavaFog, 1.0);
        } else if (!hasSkylight) {
            // Nether: colore nebbia della dimensione. End: preserva la skybox
            outColor = vec4(hasCeiling ? dimensionFog() : max(baseColor.rgb, dimensionFog()), 1.0);
        } else {
            vec3 atmoSky = computeAtmosphericSky(viewDir, worldDir, upDir, sunDir, effectiveRain);
            // Preserva eventuale disco solare / stelle già disegnati in baseColor
            float baseLuma = dot(baseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
            // Il disco sfuma nell'ultima fascia sopra l'orizzonte, senza bordi squadrati
            float discKeep = smoothstep(0.35, 0.90, baseLuma) * smoothstep(0.0, 0.16, dot(viewDir, upDir))
                           * (1.0 - effectiveRain * 0.75);
            vec3 finalSky = mix(atmoSky, max(baseColor.rgb, atmoSky), discKeep);
            outColor = vec4(finalSky, 1.0);
        }
        return;
    }

    float matAO = clamp(normalData.a, 0.25, 1.0);
    float ssao = 1.0;

#if AO_QUALITY >= 1
    vec2 px = vec2(1.0 / max(viewWidth, 1280.0), 1.0 / max(viewHeight, 720.0)) * 2.5;
    float centerLin = linearizeDepth(depth);
    float d1 = linearizeDepth(texture(depthtex0, vTexCoord + vec2( px.x,  0.0)).r);
    float d2 = linearizeDepth(texture(depthtex0, vTexCoord + vec2(-px.x,  0.0)).r);
    float d3 = linearizeDepth(texture(depthtex0, vTexCoord + vec2( 0.0,  px.y)).r);
    float d4 = linearizeDepth(texture(depthtex0, vTexCoord + vec2( 0.0, -px.y)).r);

    float occ = 0.0;
    occ += clamp((centerLin - d1) * 1.5, 0.0, 1.0) * step(abs(centerLin - d1), 1.2);
    occ += clamp((centerLin - d2) * 1.5, 0.0, 1.0) * step(abs(centerLin - d2), 1.2);
    occ += clamp((centerLin - d3) * 1.5, 0.0, 1.0) * step(abs(centerLin - d3), 1.2);
    occ += clamp((centerLin - d4) * 1.5, 0.0, 1.0) * step(abs(centerLin - d4), 1.2);
#if AO_QUALITY >= 2
    vec2 pxDiag = px * 0.7071;
    float d5 = linearizeDepth(texture(depthtex0, vTexCoord + vec2( pxDiag.x,  pxDiag.y)).r);
    float d6 = linearizeDepth(texture(depthtex0, vTexCoord + vec2(-pxDiag.x,  pxDiag.y)).r);
    float d7 = linearizeDepth(texture(depthtex0, vTexCoord + vec2( pxDiag.x, -pxDiag.y)).r);
    float d8 = linearizeDepth(texture(depthtex0, vTexCoord + vec2(-pxDiag.x, -pxDiag.y)).r);
    occ += clamp((centerLin - d5) * 1.5, 0.0, 1.0) * step(abs(centerLin - d5), 1.2);
    occ += clamp((centerLin - d6) * 1.5, 0.0, 1.0) * step(abs(centerLin - d6), 1.2);
    occ += clamp((centerLin - d7) * 1.5, 0.0, 1.0) * step(abs(centerLin - d7), 1.2);
    occ += clamp((centerLin - d8) * 1.5, 0.0, 1.0) * step(abs(centerLin - d8), 1.2);
    ssao = 1.0 - (occ * 0.045);
#else
    ssao = 1.0 - (occ * 0.08);
#endif
#endif

    vec3 sceneColor = baseColor.rgb * mix(0.88, 1.0, matAO) * ssao;

    // Aerial Perspective & Stratified Height Fog
    float dist = length(viewPos);
    if (isEyeInWater == 0 && !hasSkylight) {
        float density = hasCeiling ? 0.010 : 0.004;
        float fogFactor = clamp(1.0 - exp(-max(dist - 24.0, 0.0) * density), 0.0, hasCeiling ? 0.88 : 0.60);
        sceneColor = mix(sceneColor, dimensionFog(), fogFactor * (1.0 - emissive * 0.75));
    } else if (isEyeInWater == 0) {
        vec3 worldPos = (gbufferModelViewInverse * vec4(viewPos, 1.0)).xyz;
        float absoluteWorldY = cameraPosition.y + worldPos.y;

        // Ground mist nelle vallate (y < 85): solo con pioggia o terreno bagnato
        float heightFactor = clamp((85.0 - absoluteWorldY) / 35.0, 0.0, 1.0);
        float effectiveDensity = mix(0.0025, 0.011, effectiveRain) + heightFactor * 0.014 * effectiveRain;

        float fogStart = mix(72.0, 16.0, effectiveRain);
        float fogFactor = clamp(1.0 - exp(-max(dist - fogStart, 0.0) * effectiveDensity), 0.0, mix(0.60, 0.92, effectiveRain));

        // Le superfici emissive (lava, lanterne, bulbi) perforano la foschia lontana
        fogFactor *= (1.0 - emissive * 0.75);
        // In grotta (nessuna luce cielo agli occhi) la foschia non deve portare il colore del cielo
        fogFactor *= mix(0.08, 1.0, smoothstep(0.0, 0.6, eyeSky));

        if (fogFactor > 0.001) {
            vec3 horizonFogDir = normalize(vec3(viewDir.x, max(viewDir.y * 0.25, 0.02), viewDir.z));
            vec3 horizonWorldDir = normalize((gbufferModelViewInverse * vec4(horizonFogDir, 0.0)).xyz);
            vec3 horizonFog = computeAtmosphericSky(horizonFogDir, horizonWorldDir, upDir, sunDir, effectiveRain);
            sceneColor = mix(sceneColor, horizonFog, fogFactor);
        }

        // Bordo dei chunk: dissolvenza nel cielo dietro. Distanza orizzontale (i chunk sono un cilindro),
        // cosi' volando alto il terreno sotto i piedi non sparisce
        float border = smoothstep(far * 0.72, far * 0.96, length(worldPos.xz))
                     * smoothstep(0.0, 0.6, eyeSky);
        if (border > 0.001) {
            sceneColor = mix(sceneColor, computeAtmosphericSky(viewDir, worldDir, upDir, sunDir, effectiveRain), border);
        }
    } else if (isEyeInWater == 1) {
        // Assorbimento per canale: il rosso si perde per primo, resa blu-turchese
        vec3 transmittance = exp(-dist * vec3(0.070, 0.026, 0.019));
        transmittance = mix(transmittance, vec3(1.0), emissive * 0.60);
        sceneColor = sceneColor * transmittance + underwaterFog * (1.0 - transmittance.g);
    } else if (isEyeInWater == 2) {
        float lavaFogFactor = clamp(1.0 - exp(-dist * 0.45), 0.0, 0.98);
        sceneColor = mix(sceneColor, lavaFog, lavaFogFactor);
    }

    outColor = vec4(sceneColor, baseColor.a);
}

// ==============================================================================
// Luminary Shaders - Dimensione, ciclo giorno/notte e luce condivisi
// hasSkylight/hasCeiling sono uniform Iris: Overworld = skylight, Nether = soffitto, End = nessuno.
// ==============================================================================

uniform bool hasSkylight;
uniform bool hasCeiling;
uniform vec3 fogColor;
uniform vec3 sunPosition;
uniform vec3 upPosition;

// Luce minima (lineare) per non avere nero assoluto a lightmap 0-2
const vec3 MIN_LIGHT = vec3(0.060, 0.064, 0.075);

bool isNether() {
    return !hasSkylight && hasCeiling;
}

// Nel Nether il minimo e' caldo: quello neutro-bluastro raffredda le zone scure
vec3 minAmbientLight() {
    return isNether() ? vec3(0.078, 0.042, 0.030) : MIN_LIGHT;
}

// Altezza reale del sole: > 0 sopra l'orizzonte, < 0 sotto
float sunHeight() {
    return dot(normalize(sunPosition), normalize(upPosition));
}

float dayFactor(float h) {
    return smoothstep(-0.08, 0.25, h);
}

float twilightFactor(float h) {
    return 1.0 - smoothstep(0.02, 0.30, abs(h));
}

// Sole caldo di giorno, luna fredda e attenuata di notte; zero senza cielo
vec3 directLightColor(float h) {
    if (!hasSkylight) return vec3(0.0);
    vec3 sun = mix(vec3(1.15, 0.55, 0.22), vec3(0.92, 0.86, 0.76), smoothstep(0.05, 0.40, h));
    vec3 moon = vec3(0.22, 0.30, 0.50);
    return (h > 0.0 ? sun : moon) * smoothstep(0.0, 0.12, abs(h));
}

// Ambientale emisferico neutro per le facce in ombra (l'intensita' notturna e' gia' nella lightmap)
vec3 skyAmbientColor(float h, float upness) {
    vec3 day = mix(vec3(0.48, 0.46, 0.43), vec3(0.66, 0.68, 0.71), upness);
    vec3 night = mix(vec3(0.48, 0.50, 0.56), vec3(0.64, 0.72, 0.90), upness);
    return mix(night, day, dayFactor(h));
}

// La lightmap vanilla con gamma 2.2 schiaccia troppo le grotte
vec3 lightmapToLinear(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(1.8));
}

vec3 dimensionFog() {
    vec3 fog = pow(max(fogColor, vec3(0.0)), vec3(2.2));
    // Soglia calda molto bassa: la tinta del bioma (es. Warped Forest) resta dominante
    return isNether() ? max(fog, vec3(0.012, 0.006, 0.004)) : fog;
}

// Nebbia subacquea, condivisa tra deferred (sfondo) e superficie vista da sotto
vec3 underwaterFogColor(float eyeSky) {
    if (!hasSkylight) return vec3(0.006, 0.025, 0.05);
    return mix(vec3(0.004, 0.018, 0.038), vec3(0.028, 0.20, 0.32), dayFactor(sunHeight())) * mix(0.25, 1.0, eyeSky);
}

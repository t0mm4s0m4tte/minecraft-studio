// ==============================================================================
// Luminary Shaders - Compile-Time Option Toggles (Iris / OptiFine)
// I profili in shaders.properties controllano queste macro automaticamente.
// ==============================================================================

#define PBR_ENABLED
#define DYNAMIC_LIGHTS
#define SHADOW_ENABLED
// #define POM_ENABLED
#define RAIN_WETNESS
#define DYNAMIC_PUDDLES
#define SSR_ENABLED
// #define VOLUMETRIC_LIGHT
#define VOLUMETRIC_CLOUDS
#define WATER_CAUSTICS
#define FOLIAGE_WAVING
#define AUTO_EXPOSURE
// #define DOF_ENABLED
// #define CHROMATIC_ABERRATION
#define AA_SHARPEN
// #define MOTION_BLUR
#define TONEMAP_PRESET 0 // [0 1 2]

#define AO_QUALITY 1 // [0 1 2]
#define POM_DEPTH 0.06 // [0.02 0.04 0.06 0.08]
#define POM_STEPS 10 // [4 8 10 12 16]
#define SSR_QUALITY 1 // [0 1 2]
#define VOLUMETRIC_QUALITY 0 // [0 1 2]
#define SHADOW_QUALITY 1 // [1 2]

// Direttive shadow map lette da Iris (in shaders.properties vengono ignorate)
const int shadowMapResolution = 1024;
const float shadowDistance = 72.0;
const float shadowIntervalSize = 2.0;
const float sunPathRotation = -42.0;

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// نسخة منفصلة عن app:appVersion/appCode (تطبيق المدير) حتى لا يتأثر أحد التطبيقين بتمرير نُسخة الآخر بنفس أمر gradle.
val appVersion = (project.findProperty("checkinVersion") as String?) ?: "1.0.0"
val appCode = ((project.findProperty("checkinCode") as String?) ?: "1").toInt()
// بصمة SHA-256 لشهادة توقيع التطبيقات الرسمية (نفس مفتاح التوقيع المستعمل بتطبيق المدير release.p12)
val expectedCert = "1136d9b254eb42bcbfa7c8d2e91c8cee9147dee2f0c3d393a23f413f58176347"

android {
    namespace = "com.ozhr.checkin"
    compileSdk = 34
    defaultConfig {
        applicationId = "com.ozhr.checkin"
        minSdk = 26
        targetSdk = 34
        versionCode = appCode
        versionName = appVersion
        buildConfigField("String", "EXPECTED_CERT", "\"$expectedCert\"")
    }
    signingConfigs {
        create("release") {
            storeFile = file("../release.p12")
            storePassword = System.getenv("OZ_STORE_PASS") ?: "OzHr-Mobile-2026"
            keyAlias = "ozhr"
            keyPassword = System.getenv("OZ_STORE_PASS") ?: "OzHr-Mobile-2026"
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.getByName("release")
        }
    }
    buildFeatures { buildConfig = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("androidx.biometric:biometric:1.1.0")
    implementation("com.journeyapps:zxing-android-embedded:4.3.0")
}

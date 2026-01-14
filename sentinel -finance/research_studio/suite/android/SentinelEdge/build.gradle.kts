plugins {
    kotlin("multiplatform") version "1.9.10" apply false
    id("com.android.application") version "8.1.2" apply false
}

allprojects {
    repositories {
        google()
        mavenCentral()
    }
}

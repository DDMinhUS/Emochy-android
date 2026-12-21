package com.mochyy.mochymusic.core.updater

import com.mochyy.mochymusic.BuildConfig
import org.junit.Assert.*
import org.junit.Test

class EmochyUpdateTest {
    @Test fun publishedEmochyApksAreAcceptedByTheDownloader() {
        assertTrue(ApkVerifier.isAllowedUpdateUrl("https://github.com/DDMinhUS/Emochy-android/releases/download/emochy-10.4.3/Emochy-10.4.3-stable-arm64.apk"))
        assertTrue(ApkVerifier.isAllowedUpdateUrl("https://github.com/DDMinhUS/Emochy-android/releases/download/emochy-nightly-10.4.3.1/Emochy-10.4.3.1-nightly-arm64.apk"))
        assertTrue(ApkVerifier.isAllowedUpdateUrl("https://release-assets.githubusercontent.com/github-production-release-asset/file.apk"))
    }

    @Test fun foreignRepositoriesAndInsecureLinksStayBlocked() {
        assertFalse(ApkVerifier.isAllowedUpdateUrl("https://github.com/realidkroo/Mochy-Music/releases/download/v10.4.3/app.apk"))
        assertFalse(ApkVerifier.isAllowedUpdateUrl("https://github.com/attacker/Emochy-android/releases/download/v10.4.3/app.apk"))
        assertFalse(ApkVerifier.isAllowedUpdateUrl("http://github.com/DDMinhUS/Emochy-android/releases/download/v10.4.3/app.apk"))
        assertFalse(ApkVerifier.isAllowedUpdateUrl("https://github.com/DDMinhUS/Emochy-android-evil/releases/download/v10.4.3/app.apk"))
        assertFalse(ApkVerifier.isAllowedUpdateUrl("https://user:password@github.com/DDMinhUS/Emochy-android/releases/download/v10.4.3/app.apk"))
    }

    @Test fun theInstalledVersionNeverOffersItselfAgain() {
        assertFalse(isNewerThanInstalled(BuildConfig.VERSION_NAME))
        assertEquals(0, parseFullVersion(BuildConfig.VERSION_NAME).compareTo(parseFullVersion("Emochy ${BuildConfig.VERSION_NAME} • Emu")))
        assertFalse(isNewerThanInstalled("10.4.1"))
    }

    @Test fun channelsHaveConsistentNumericOrdering() {
        assertTrue(parseFullVersion("10.4.3.1") > parseFullVersion("10.4.3"))
        assertTrue(parseFullVersion("10.4.4") > parseFullVersion("10.4.3.1"))
        assertTrue(parseFullVersion("10.4.10") > parseFullVersion("10.4.9"))
    }

    @Test fun editionIdentityAndRepositoryAreConsistent() {
        assertEquals("DDMinhUS", GithubOwner)
        assertEquals("Emochy-android", GithubRepo)
        assertEquals("com.emu.emochy" + if (BuildConfig.DEBUG) ".debug" else "", BuildConfig.APPLICATION_ID)
        assertEquals("https://emochy.vercel.app", WebsiteUrl)
    }
}

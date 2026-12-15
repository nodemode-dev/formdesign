package ai.nodemode.formdesign

import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.security.GeneralSecurityException
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

object Secrets {
    private const val STORE = "AndroidKeyStore"
    private const val ALIAS = "formdesign-provider-keys"
    private const val CIPHER = "AES/GCM/NoPadding"
    private const val IV = 12

    private fun stored(): SecretKey? = KeyStore.getInstance(STORE).apply { load(null) }.getKey(ALIAS, null) as? SecretKey

    @JvmStatic
    @Synchronized
    fun wrap(dataKey: ByteArray): ByteArray {
        val key = stored() ?: KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, STORE).apply {
            init(
                KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                    .setKeySize(256)
                    .build()
            )
        }.generateKey()
        val cipher = Cipher.getInstance(CIPHER).apply { init(Cipher.ENCRYPT_MODE, key) }
        return cipher.iv + cipher.doFinal(dataKey)
    }

    @JvmStatic
    @Synchronized
    fun unwrap(blob: ByteArray): ByteArray {
        val key = stored() ?: throw IllegalStateException("the Android Keystore no longer holds the key that protects FormDesign's provider keys")
        if (blob.size <= IV) throw IllegalStateException("the wrapped provider key is damaged")
        return try {
            val cipher = Cipher.getInstance(CIPHER).apply { init(Cipher.DECRYPT_MODE, key, GCMParameterSpec(128, blob, 0, IV)) }
            cipher.doFinal(blob, IV, blob.size - IV)
        } catch (e: GeneralSecurityException) {
            throw IllegalStateException("the Android Keystore could not unwrap FormDesign's provider key: ${e.message ?: e.javaClass.simpleName}")
        }
    }
}

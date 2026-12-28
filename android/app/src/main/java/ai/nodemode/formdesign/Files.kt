package ai.nodemode.formdesign

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream

object Files {
    private const val NAME_MAX = 120
    private const val BYTES_MAX = 200
    private val unsafe = Regex("[^\\p{L}\\p{M}\\p{N} ._()-]")
    private val kinds = listOf(".fdes", ".idml")

    fun home(context: Context): File = File(context.filesDir, "FormDesign").canonicalFile

    fun inside(context: Context, path: String): File? {
        val file = runCatching { File(path).canonicalFile }.getOrNull() ?: return null
        val root = home(context)
        return file.takeIf { it.isFile && it.path.startsWith(root.path + File.separator) }
    }

    fun displayName(context: Context, uri: Uri): String? = runCatching {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) cursor.getString(0) else null
        }
    }.getOrNull() ?: uri.lastPathSegment?.substringAfterLast('/')

    fun bringIn(context: Context, uri: Uri, mime: String?): File? = runCatching {
        val given = displayName(context, uri)?.let { unsafe.replace(it, "_").trim('.', ' ') }.orEmpty()
        val ending = kinds.firstOrNull { given.lowercase().endsWith(it) } ?: if (mime?.contains("idml") == true) ".idml" else ".fdes"
        var cut = given.ifEmpty { "Document$ending" }.take(NAME_MAX)
        while (cut.toByteArray().size > BYTES_MAX) cut = cut.dropLast(1)
        val stem = if (cut.lowercase().endsWith(ending)) cut else "$cut$ending"
        val inbox = File(home(context), "Inbox").apply { mkdirs() }
        var target = File(inbox, stem)
        var n = 2
        while (target.exists()) target = File(inbox, "${stem.removeSuffix(ending)} ($n)$ending").also { n++ }
        context.contentResolver.openInputStream(uri)?.use { input -> FileOutputStream(target).use { input.copyTo(it) } }
            ?: return null
        target
    }.getOrNull()

    fun copyOut(context: Context, file: File, uri: Uri): Boolean = runCatching {
        context.contentResolver.openOutputStream(uri, "wt")?.use { out -> FileInputStream(file).use { it.copyTo(out) } } != null
    }.getOrDefault(false)
}

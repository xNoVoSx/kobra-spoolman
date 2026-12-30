package io.github.xnovosx.kobraspoolman.data

import android.content.Context
import android.graphics.Bitmap
import android.graphics.ImageDecoder
import android.graphics.Matrix
import android.net.Uri
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.TextRecognizer
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import com.google.zxing.BinaryBitmap
import com.google.zxing.DecodeHintType
import com.google.zxing.MultiFormatReader
import com.google.zxing.NotFoundException
import com.google.zxing.RGBLuminanceSource
import com.google.zxing.common.HybridBinarizer
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException
import kotlin.math.max

/** Text and barcode of a label photo, read on the phone (ML Kit from Play services, ZXing). */
object LabelReader {
    private const val MAX_SIDE = 2400
    private const val GOOD = 3           // score from which the photo is taken as the right way up

    suspend fun read(context: Context, uri: Uri): LabelText = withContext(Dispatchers.Default) {
        val photo = load(context, uri)
        val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
        try {
            var lines = emptyList<String>()
            var barcode: String? = null
            var best = -1
            // labels sit sideways on spools: turn the photo until the text makes sense
            for (angle in listOf(0, 90, 270, 180)) {
                val turned = turn(photo, angle)
                val found = text(recognizer, turned)
                barcode = barcode ?: barcode(turned)
                val score = labelScore(found)
                if (score > best) {
                    best = score
                    lines = found
                }
                if (score >= GOOD && barcode != null) break
            }
            LabelText(lines, listOfNotNull(barcode))
        } finally {
            recognizer.close()
        }
    }

    private fun load(context: Context, uri: Uri): Bitmap =
        ImageDecoder.decodeBitmap(ImageDecoder.createSource(context.contentResolver, uri)) { decoder, info, _ ->
            decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE          // ZXing reads the pixels
            val side = max(info.size.width, info.size.height)
            if (side > MAX_SIDE) {
                decoder.setTargetSize(info.size.width * MAX_SIDE / side, info.size.height * MAX_SIDE / side)
            }
        }

    private fun turn(b: Bitmap, angle: Int): Bitmap =
        if (angle == 0) b
        else Bitmap.createBitmap(b, 0, 0, b.width, b.height, Matrix().apply { postRotate(angle.toFloat()) }, true)

    private suspend fun text(recognizer: TextRecognizer, b: Bitmap): List<String> =
        suspendCancellableCoroutine { cont ->
            recognizer.process(InputImage.fromBitmap(b, 0))
                .addOnSuccessListener { r -> cont.resume(r.textBlocks.flatMap { block -> block.lines.map { it.text } }) }
                .addOnFailureListener { cont.resumeWithException(it) }
        }

    private fun barcode(b: Bitmap): String? {
        val pixels = IntArray(b.width * b.height)
        b.getPixels(pixels, 0, b.width, 0, 0, b.width, b.height)
        val image = BinaryBitmap(HybridBinarizer(RGBLuminanceSource(b.width, b.height, pixels)))
        return try {
            MultiFormatReader().decode(image, mapOf(DecodeHintType.TRY_HARDER to true)).text
        } catch (_: NotFoundException) {
            null
        }
    }
}

package io.github.xnovosx.kobraspoolman.data

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.contentOrNull
import kotlin.math.roundToInt

/** What the phone read from a label photo, sent to the bridge (POST /api/app/label). */
@Serializable
data class LabelText(val lines: List<String>, val barcodes: List<String>)

/** The bridge's proposal (bridge/app/acebridge/label.py). match = this filament exists already. */
@Serializable
data class LabelProposal(
    val barcode: String? = null,
    val match: Int? = null,
    @SerialName("vendor_id") val vendorId: Int? = null,
    val vendor: String? = null,
    val name: String? = null,
    @SerialName("color_hex") val colorHex: String? = null,
    /** Body for a new filament without name, vendor and colour (values of a sibling filament or of the label). */
    val filament: JsonObject = JsonObject(emptyMap()),
    @SerialName("copied_from") val copiedFrom: String? = null,
)

/** The fields of the check form (texts, as the user types them). */
data class LabelForm(
    val vendor: String = "",
    val name: String = "",
    val material: String = "",
    val color: String = "",
    val nozzle: String = "",
    val bed: String = "",
    val weight: String = "",
) {
    /** A new filament needs maker, name, material and a readable colour (or none). */
    val complete: Boolean
        get() = vendor.isNotBlank() && name.isNotBlank() && material.isNotBlank() &&
            (color.isBlank() || HEX.matches(color.removePrefix("#")))

    /** Body for POST /api/app/filament: the proposal, overridden by what stands in the form. */
    fun filamentJson(p: LabelProposal, vendorId: Int): JsonObject {
        val body = LinkedHashMap(p.filament)
        body["name"] = JsonPrimitive(name.trim())
        body["material"] = JsonPrimitive(material.trim())
        body["vendor_id"] = JsonPrimitive(vendorId)
        if (color.isNotBlank()) body["color_hex"] = JsonPrimitive(color.removePrefix("#").uppercase())
        fun number(key: String, text: String) {
            val v = FilamentDraft.number(text.trim())
            if (v == null) body.remove(key) else body[key] = JsonPrimitive(v.roundToInt())
        }
        number("settings_extruder_temp", nozzle)
        number("settings_bed_temp", bed)
        number("weight", weight)
        p.barcode?.let { body["article_number"] = JsonPrimitive(it) }
        return JsonObject(body)
    }

    companion object {
        private val HEX = Regex("[0-9A-Fa-f]{6}")

        fun from(p: LabelProposal): LabelForm {
            fun value(key: String) = (p.filament[key] as? JsonPrimitive)?.contentOrNull?.removeSuffix(".0").orEmpty()
            return LabelForm(
                vendor = p.vendor.orEmpty(), name = p.name.orEmpty(), material = value("material"),
                color = p.colorHex.orEmpty(), nozzle = value("settings_extruder_temp"),
                bed = value("settings_bed_temp"), weight = value("weight"),
            )
        }
    }
}

private val LABEL_WORDS = Regex("""PLA|PETG|PCTG|ABS|ASA|TPU|temp|1[.,]75|\d\s*kg""", RegexOption.IGNORE_CASE)

/** How much the text looks like a filament label - to find out which way up the photo is. */
fun labelScore(lines: List<String>): Int = lines.sumOf { LABEL_WORDS.findAll(it).count() }

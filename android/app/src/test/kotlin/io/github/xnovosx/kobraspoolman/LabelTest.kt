package io.github.xnovosx.kobraspoolman

import io.github.xnovosx.kobraspoolman.data.LabelForm
import io.github.xnovosx.kobraspoolman.data.LabelProposal
import io.github.xnovosx.kobraspoolman.data.labelScore
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class LabelTest {
    private val answer = """{"barcode": "07460927E", "match": null, "vendor_id": 2, "vendor": "Sunlu",
        "name": "PETG 2.0 Black", "color_hex": "000000", "copied_from": null, "read": {},
        "filament": {"material": "PETG", "density": 1.22, "weight": 1000.0, "settings_extruder_temp": 250,
                     "extra": {"vorlage": "Template PETG"}}}"""
    private val proposal = Json { ignoreUnknownKeys = true }.decodeFromString(LabelProposal.serializer(), answer)

    @Test
    fun formStartsWithTheProposal() {
        val f = LabelForm.from(proposal)
        assertEquals(LabelForm("Sunlu", "PETG 2.0 Black", "PETG", "000000", "250", "", "1000"), f)
        assertTrue(f.complete)
        assertFalse(f.copy(vendor = "").complete)
        assertFalse(f.copy(color = "black").complete)
    }

    @Test
    fun filamentBodyTakesTheFormOverTheProposal() {
        val body = LabelForm.from(proposal).copy(name = "PETG 2.0 Schwarz", nozzle = "", bed = "75")
            .filamentJson(proposal, 2)
        assertEquals("PETG 2.0 Schwarz", body["name"]?.jsonPrimitive?.content)
        assertEquals("75", body["settings_bed_temp"]?.jsonPrimitive?.content)
        assertNull(body["settings_extruder_temp"])
        assertEquals("07460927E", body["article_number"]?.jsonPrimitive?.content)
        assertEquals("1.22", body["density"]?.jsonPrimitive?.content)
        assertTrue("extra" in body)
    }

    @Test
    fun scoreTellsALabelFromGarbage() {
        assertTrue(labelScore(listOf("PETG2.0 Black 1.75mm", "Print Temp:230-240", "1kg")) >= 3)
        assertEquals(0, labelScore(listOf("5w l8 ~~", "|||||")))
    }
}

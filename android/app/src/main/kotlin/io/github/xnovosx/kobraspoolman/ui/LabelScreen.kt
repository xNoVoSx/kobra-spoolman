package io.github.xnovosx.kobraspoolman.ui

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.core.content.FileProvider
import io.github.xnovosx.kobraspoolman.data.Catalog
import io.github.xnovosx.kobraspoolman.data.LabelForm
import io.github.xnovosx.kobraspoolman.data.LabelProposal
import io.github.xnovosx.kobraspoolman.data.tr
import io.github.xnovosx.kobraspoolman.ui.theme.K
import java.io.File

/** Where the camera app writes the label photo (one file, overwritten each time). */
private fun photoUri(context: Context): Uri {
    val file = File(File(context.cacheDir, "label").apply { mkdirs() }, "label.jpg")
    return FileProvider.getUriForFile(context, context.packageName + ".label", file)
}

/** New spool from a photo of its label: photograph, check what was read, create. */
@Composable
fun LabelScreen(
    catalog: Catalog?,
    proposal: LabelProposal?,
    canWrite: Boolean,
    busy: Boolean,
    contentPadding: PaddingValues,
    onLoad: () -> Unit,
    onPhoto: (Uri) -> Unit,
    onCancel: () -> Unit,
    onCreate: (LabelForm) -> Unit,
) {
    LaunchedEffect(Unit) { onLoad() }
    val context = LocalContext.current
    val camera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { taken ->
        if (taken) onPhoto(photoUri(context))
    }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) camera.launch(photoUri(context))
    }
    val gallery = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) onPhoto(uri)
    }

    // the form starts with the proposal and keeps what the user types until the next photo
    var shown by rememberSaveable { mutableStateOf("") }
    var vendor by rememberSaveable { mutableStateOf("") }
    var name by rememberSaveable { mutableStateOf("") }
    var material by rememberSaveable { mutableStateOf("") }
    var color by rememberSaveable { mutableStateOf("") }
    var nozzle by rememberSaveable { mutableStateOf("") }
    var bed by rememberSaveable { mutableStateOf("") }
    var weight by rememberSaveable { mutableStateOf("") }
    LaunchedEffect(proposal) {
        val p = proposal ?: return@LaunchedEffect
        if (p.toString() == shown) return@LaunchedEffect
        shown = p.toString()
        LabelForm.from(p).let {
            vendor = it.vendor; name = it.name; material = it.material; color = it.color
            nozzle = it.nozzle; bed = it.bed; weight = it.weight
        }
    }
    val form = LabelForm(vendor, name, material, color, nozzle, bed, weight)
    val match = proposal?.match?.let { id -> catalog?.filaments?.firstOrNull { it.filamentId == id } }

    Column(
        Modifier.fillMaxSize().background(K.Ground).imePadding().verticalScroll(rememberScrollState())
            .padding(start = 20.dp, end = 20.dp, top = contentPadding.calculateTopPadding() + 16.dp,
                bottom = contentPadding.calculateBottomPadding() + 16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            RoundIconButton(KIcons.Close, tr("Cancel"), onCancel)
            Text(tr("From a label photo"), style = MaterialTheme.typography.headlineSmall)
        }
        if (proposal == null) Hint(tr("Photograph the label so that the text fills most of the picture."))
        PrimaryButton(if (proposal == null) tr("Take a photo") else tr("Take another photo"), onClick = {
            if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                camera.launch(photoUri(context))
            } else {
                permission.launch(Manifest.permission.CAMERA)
            }
        }, modifier = Modifier.fillMaxWidth(), enabled = !busy)
        SecondaryButton(tr("Choose a picture"), {
            gallery.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
        }, Modifier.fillMaxWidth(), enabled = !busy)
        if (busy) Text(tr("Reading the label …"), style = MaterialTheme.typography.bodySmall, color = K.Muted)
        if (proposal == null) return@Column

        if (proposal.match != null) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                SpoolDisc(match?.color ?: proposal.colorHex, 40.dp)
                Text(match?.displayName ?: proposal.name.orEmpty(), style = MaterialTheme.typography.titleMedium)
            }
            Hint(tr("This filament exists already – only a new spool is created."))
        } else {
            Hint(tr("Please check – text recognition can be wrong."))
            proposal.copiedFrom?.let { Hint(tr("Other values copied from {name}.", "name" to it)) }
            Field(tr("Vendor"), vendor, { vendor = it })
            Field(tr("Name"), name, { name = it })
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                Field(tr("Material"), material, { material = it }, Modifier.weight(1f))
                Field(tr("Colour (RRGGBB)"), color, { color = it }, Modifier.weight(1f))
                SpoolDisc(color.removePrefix("#"), 36.dp)
            }
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Field(tr("Nozzle") + " (°C)", nozzle, { nozzle = it }, Modifier.weight(1f), number = true)
                Field(tr("Bed textured") + " (°C)", bed, { bed = it }, Modifier.weight(1f), number = true)
            }
        }
        Field(tr("Initial weight (g)"), weight, { weight = it }, number = true)
        PrimaryButton(tr("Create spool"), onClick = { onCreate(form) }, modifier = Modifier.fillMaxWidth(),
            enabled = canWrite && !busy && (proposal.match != null || form.complete))
        if (!canWrite) Hint(tr("Creating only works once the app is paired (Settings)."))
    }
}

@Composable
private fun Field(label: String, value: String, onChange: (String) -> Unit, modifier: Modifier = Modifier,
                  number: Boolean = false) {
    OutlinedTextField(
        value = value, onValueChange = onChange, label = { Text(label) }, singleLine = true,
        modifier = modifier.fillMaxWidth(), shape = RoundedCornerShape(12.dp),
        keyboardOptions = KeyboardOptions(keyboardType = if (number) KeyboardType.Decimal else KeyboardType.Text),
    )
}

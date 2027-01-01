# kotlinx.serialization: Serializer der @Serializable-Klassen behalten
-keepattributes *Annotation*, InnerClasses
-keepclassmembers @kotlinx.serialization.Serializable class ** {
    *** Companion;
    kotlinx.serialization.KSerializer serializer(...);
}

# ML Kit creates its components by reflection (names from the merged manifest). The library's own rule keeps the class
# names only; R8 full mode then drops the constructors, nothing registers and TextRecognition.getClient() fails.
-keep class * implements com.google.firebase.components.ComponentRegistrar { <init>(); }

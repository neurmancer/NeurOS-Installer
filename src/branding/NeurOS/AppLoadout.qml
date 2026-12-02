import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0

Item {
    id: root
    implicitWidth: 800; implicitHeight: 560
    property bool selectionValid: true
    function save() {
        if (selectionValid) {
            Global.insert("neurosAppFirefox", firefox.checked)
            Global.insert("neurosAppDolphin", dolphin.checked)
        }
    }
    Component.onCompleted: {
        const hasFirefox = Global.contains("neurosAppFirefox")
        const hasDolphin = Global.contains("neurosAppDolphin")
        if (!hasFirefox && !hasDolphin) {
            save()
            return
        }
        const firefoxValue = Global.value("neurosAppFirefox")
        const dolphinValue = Global.value("neurosAppDolphin")
        selectionValid = hasFirefox && hasDolphin && typeof firefoxValue === "boolean" && typeof dolphinValue === "boolean"
        if (selectionValid) {
            firefox.checked = firefoxValue
            dolphin.checked = dolphinValue
        }
    }
    Rectangle { anchors.fill: parent; color: "#090d14" }
    component AppChoice: CheckBox {
        id: choice
        property string description: ""
        Layout.fillWidth: true; implicitHeight: 86
        spacing: 12; leftPadding: 18
        indicator: Rectangle {
            x: choice.leftPadding; anchors.verticalCenter: parent.verticalCenter
            width: 20; height: 20; color: "#101620"
            border.color: choice.activeFocus ? "#75f4b7" : "#b184ee"
            Text { anchors.centerIn: parent; text: "✓"; color: "#8cf7c4"; visible: choice.checked }
        }
        contentItem: Column {
            leftPadding: choice.indicator.width + choice.spacing; spacing: 6
            Text { text: choice.text; color: "#eee8ff"; font.bold: true; font.pixelSize: 15 }
            Text { text: choice.description; color: "#9ca6ba"; font.pixelSize: 12 }
        }
        background: Rectangle { color: "#101620"; border.color: choice.activeFocus ? "#75f4b7" : "#30394b" }
        onToggled: root.save()
    }
    ColumnLayout {
        anchors.fill: parent; anchors.margins: 28; spacing: 16
        Text { text: "DEPLOYMENT / APP LOADOUT"; color: "#b391e5"; font.family: "DejaVu Sans Mono"; font.pixelSize: 11 }
        Rectangle { Layout.fillWidth: true; height: 1; color: "#523c70" }
        Text { text: "Choose your loadout."; color: "#f2edff"; font.bold: true; font.pixelSize: 32 }
        Text { Layout.fillWidth: true; wrapMode: Text.WordWrap; color: "#a5adbf"; text: "These apps are included in the live image. Unchecked apps are removed from the installed system." }
        AppChoice { id: firefox; objectName: "firefoxChoice"; text: "Firefox"; description: "Web browser"; checked: true; enabled: root.selectionValid }
        AppChoice { id: dolphin; objectName: "dolphinChoice"; text: "Dolphin"; description: "File manager"; checked: true; enabled: root.selectionValid }
        Text { Layout.fillWidth: true; wrapMode: Text.WordWrap; visible: !root.selectionValid; color: "#ff9b9b"; text: "Application choices are invalid. Restart the installer before continuing." }
        Text { Layout.fillWidth: true; wrapMode: Text.WordWrap; color: "#8e99ad"; text: "Axon, Radioport and the NeurOS desktop remain part of the base installation." }
        Item { Layout.fillHeight: true }
    }
}

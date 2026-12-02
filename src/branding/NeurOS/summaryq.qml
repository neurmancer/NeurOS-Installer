import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0

// Calamares supplies the summaries, including the actual partition jobs.
Item {
    id: root
    implicitWidth: 800; implicitHeight: 560
    property string identity: ""
    property string location: ""
    property string applications: ""
    function stored(key) {
        let value = Global.value(key)
        return value === undefined || value === null || value === "" ? "Not set" : String(value)
    }
    function refreshChoices() {
        identity = stored("username") + " @ " + stored("hostname")
        location = stored("locale") + " · " + stored("locationRegion") + "/" + stored("locationZone") + " · " + stored("keyboardLayout")
        applications = applicationSummary(Global.value("neurosAppFirefox"), Global.value("neurosAppDolphin"))
    }
    function applicationSummary(firefox, dolphin) {
        if (typeof firefox !== "boolean" || typeof dolphin !== "boolean")
            return "Unavailable — restart installer"
        return "Firefox: " + (firefox ? "included" : "not included") +
               " · Dolphin: " + (dolphin ? "included" : "not included")
    }
    Component.onCompleted: refreshChoices()
    // Calamares emits changed() while its GlobalStorage mutex is still held.
    // Reading Global synchronously in this callback deadlocks the UI thread.
    Connections { target: Global; function onChanged() { Qt.callLater(root.refreshChoices) } }
    Rectangle { anchors.fill: parent; color: "#090d14" }
    ColumnLayout {
        anchors.fill: parent; anchors.margins: 28; spacing: 16
        Text { text: "DEPLOYMENT / FINAL SCAN"; color: "#b391e5"; font.family: "DejaVu Sans Mono"; font.pixelSize: 11 }
        Rectangle { Layout.fillWidth: true; height: 1; color: "#523c70" }
        Text { text: "Run the final scan."; color: "#f2edff"; font.bold: true; font.pixelSize: 32 }
        Text { text: "Review the selected disk and all changes before continuing. Installation can erase data."; color: "#e5b3b3"; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        Rectangle {
            Layout.fillWidth: true; implicitHeight: choices.implicitHeight + 24
            color: "#101620"; border.color: "#30394b"
            Column {
                id: choices; x: 12; y: 12; width: parent.width - 24; spacing: 6
                Text { objectName: "identitySummary"; width: parent.width; text: "IDENTITY  /  " + root.identity; textFormat: Text.PlainText; color: "#dedee9"; wrapMode: Text.Wrap }
                Text { objectName: "locationSummary"; width: parent.width; text: "LOCATION / KEYBOARD  /  " + root.location; textFormat: Text.PlainText; color: "#dedee9"; wrapMode: Text.Wrap }
                Text { objectName: "applicationSummary"; width: parent.width; text: "APPLICATIONS  /  " + root.applications; textFormat: Text.PlainText; color: "#dedee9"; wrapMode: Text.Wrap }
            }
        }
        ListView {
            id: summaries
            Layout.fillWidth: true; Layout.fillHeight: true
            clip: true; spacing: 10; model: config.summaryModel
            delegate: Rectangle {
                required property string title
                required property string message
                width: summaries.width; implicitHeight: content.implicitHeight + 32
                color: "#101620"; border.color: "#30394b"
                Column {
                    id: content; x: 16; y: 16; width: parent.width - 32; spacing: 8
                    Text { objectName: "summaryTitle"; width: parent.width; text: title; color: "#b391e5"; font.family: "DejaVu Sans Mono"; font.pixelSize: 11; font.bold: true; wrapMode: Text.Wrap }
                    Text { objectName: "summaryMessage"; width: parent.width; text: message; textFormat: Text.RichText; color: "#dedee9"; font.pixelSize: 13; wrapMode: Text.Wrap }
                }
            }
            ScrollBar.vertical: ScrollBar { }
        }
    }
}

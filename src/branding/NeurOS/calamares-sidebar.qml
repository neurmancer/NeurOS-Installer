import io.calamares.ui 1.0
import io.calamares.core 1.0
import QtQuick
import QtQuick.Layouts

Rectangle {
    color: "#0c1018"
    implicitWidth: 238; implicitHeight: 600
    function stepName(name) {
        switch (name) {
        case "Welcome": return "Jack in"
        case "Location": return "Coordinates"
        case "Keyboard": return "Input deck"
        case "Partitions": return "Storage"
        case "Users": return "Identity"
        case "Summary": return "Final scan"
        default: return name
        }
    }
    ColumnLayout {
        anchors.fill: parent; anchors.margins: 14; spacing: 5
        RowLayout {
            Layout.fillWidth: true; Layout.bottomMargin: 18
            Image { source: "assets/mark.svg"; sourceSize.width: 38; sourceSize.height: 42; Layout.preferredWidth: 38; Layout.preferredHeight: 42; fillMode: Image.PreserveAspectFit }
            Text { text: "NeurOS"; color: "#f2eff9"; font.bold: true; font.pixelSize: 21 }
        }
        Text { Layout.leftMargin: 10; Layout.bottomMargin: 10; text: "INITIALIZATION SEQUENCE"; color: "#8892a6"; font.family: "DejaVu Sans Mono"; font.pixelSize: 9 }
        Repeater {
            model: ViewManager
            delegate: Rectangle {
                required property int index
                required property string display
                Layout.fillWidth: true; implicitHeight: 46
                color: index === ViewManager.currentStepIndex ? "#21192f" : "transparent"
                border.color: index === ViewManager.currentStepIndex ? "#5d407d" : "transparent"
                Rectangle { width: 3; height: parent.height; color: "#b384fc"; visible: index === ViewManager.currentStepIndex }
                Row {
                    anchors.verticalCenter: parent.verticalCenter; x: 12; spacing: 14
                    Text { text: index < ViewManager.currentStepIndex ? "✓" : (index + 1 < 10 ? "0" : "") + (index + 1); color: "#b391e5"; font.family: "DejaVu Sans Mono"; font.pixelSize: 11 }
                    Text { text: stepName(display); color: index === ViewManager.currentStepIndex ? "#eee6fc" : "#9097a9"; font.pixelSize: 12 }
                }
            }
        }
        Item { Layout.fillHeight: true }
        Text { Layout.leftMargin: 10; text: "NSD / BUILT TO BE YOURS"; color: "#58657a"; font.family: "DejaVu Sans Mono"; font.pixelSize: 8 }
    }
}

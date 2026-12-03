import io.calamares.ui 1.0
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: navigation
    color: "#0c1018"; height: 64
    // Calamares returns Qt widget mnemonic markers; plain QML Text displays
    // them literally. Keep escaped ampersands while removing the markers.
    function displayLabel(label) {
        return label.replace(/&&/g, "\u0001").replace(/&/g, "").replace(/\u0001/g, "&")
    }
    component NavButton: Button {
        implicitWidth: 110; implicitHeight: 42
        contentItem: Text { text: parent.text; color: parent.enabled ? "#eee6fc" : "#687184"; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; font.pixelSize: 12 }
        background: Rectangle { color: parent.activeFocus ? "#30213f" : "#191724"; border.color: parent.activeFocus ? "#79efb7" : parent.enabled ? "#58416f" : "#2c303d"; border.width: parent.activeFocus ? 2 : 1 }
    }
    RowLayout {
        anchors.fill: parent; anchors.leftMargin: 24; anchors.rightMargin: 24; spacing: 10
        Text { text: "YOUR NEXT SYSTEM IS ON THE LINE"; color: "#a78bbd"; font.family: "DejaVu Sans Mono"; font.pixelSize: 9; Layout.fillWidth: true; elide: Text.ElideRight }
        NavButton { objectName: "neurosBack"; text: navigation.displayLabel(ViewManager.backLabel); visible: ViewManager.backAndNextVisible; enabled: ViewManager.backEnabled; onClicked: ViewManager.back() }
        NavButton { objectName: "neurosNext"; text: navigation.displayLabel(ViewManager.nextLabel); visible: ViewManager.backAndNextVisible; enabled: ViewManager.nextEnabled; onClicked: ViewManager.next() }
        NavButton { objectName: "neurosQuit"; text: navigation.displayLabel(ViewManager.quitLabel); visible: ViewManager.quitVisible; enabled: ViewManager.quitEnabled; onClicked: ViewManager.quit() }
    }
}

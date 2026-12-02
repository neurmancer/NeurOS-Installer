import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    implicitWidth: 800; implicitHeight: 560
    Rectangle { anchors.fill: parent; color: "#090d14" }
    ColumnLayout {
        anchors.fill: parent; anchors.margins: 28; spacing: 16
        Text { text: "SIGNAL FOUND. HELLO, OPERATOR."; color: "#74efb8"; font.family: "DejaVu Sans Mono"; font.pixelSize: 11 }
        Text { text: "Your machine.\nYour rules."; color: "#f2edff"; font.bold: true; font.pixelSize: 40 }
        Text { text: "A fresh system. A new signal. A desktop with a pulse."; color: "#a5adbf"; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        Rectangle { Layout.fillWidth: true; height: 1; color: "#523c70" }
        Text {
            Layout.fillWidth: true; wrapMode: Text.WordWrap
            color: config.requirementsModel.satisfiedMandatory ? "#74efb8" : "#ff9b9b"
            text: config.requirementsModel.satisfiedMandatory ? "System requirements met." : "System requirements are not met. Installation cannot continue."
        }
        ListView {
            Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 5
            model: config.requirementsModel
            delegate: Rectangle {
                required property bool satisfied
                required property bool mandatory
                required property string details
                required property string negatedText
                width: ListView.view.width; height: line.implicitHeight + 18
                color: satisfied ? "#101b1a" : mandatory ? "#28191d" : "#28241a"
                Text { id: line; anchors.fill: parent; anchors.margins: 9; color: "#d8dbe6"; wrapMode: Text.WordWrap; text: parent.satisfied ? parent.details : parent.negatedText }
            }
            ScrollBar.vertical: ScrollBar { }
        }
        ComboBox {
            Layout.fillWidth: true
            Accessible.name: "Installer language"
            model: config.languagesModel; textRole: "label"
            currentIndex: config.localeIndex
            onActivated: config.localeIndex = currentIndex
        }
    }
}

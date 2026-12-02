import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

// Calamares owns validation and account creation; this page edits its Config.
Item {
    implicitWidth: 800; implicitHeight: 560
    Rectangle { anchors.fill: parent; color: "#090d14" }
    component Entry: ColumnLayout {
        property alias text: input.text
        property alias placeholderText: input.placeholderText
        property alias echoMode: input.echoMode
        property string accessibleName: ""
        property string label: ""
        signal edited(string value)
        spacing: 8
        Text { text: parent.label.toUpperCase(); color: "#8c93a8"; font.family: "DejaVu Sans Mono"; font.pixelSize: 10; font.letterSpacing: 1.3 }
        TextField {
            id: input
            objectName: parent.accessibleName
            Layout.fillWidth: true; implicitHeight: 47
            color: "#edf0f6"; placeholderTextColor: "#636c80"
            Accessible.name: parent.accessibleName
            leftPadding: 14; selectByMouse: true
            onTextEdited: parent.edited(text)
            background: Rectangle { color: "#101620"; border.color: input.activeFocus ? "#b289f9" : "#303646" }
        }
    }
    ColumnLayout {
        anchors.fill: parent; anchors.margins: 28; spacing: 16
        Text { text: "DEPLOYMENT / IDENTITY"; color: "#b391e5"; font.family: "DejaVu Sans Mono"; font.pixelSize: 11 }
        Rectangle { Layout.fillWidth: true; height: 1; color: "#523c70" }
        Text { text: "Register your identity."; color: "#f2edff"; font.bold: true; font.pixelSize: 32 }
        Text { text: "Choose your handle, name your machine and protect your account."; color: "#a5adbf"; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        Entry { Layout.fillWidth: true; label: "Your name"; accessibleName: label; text: config.fullName; onEdited: value => config.setFullName(value) }
        RowLayout {
            Layout.fillWidth: true; spacing: 22
            Entry { Layout.fillWidth: true; label: "Handle / username"; accessibleName: label; text: config.loginName; onEdited: value => config.setLoginName(value) }
            Entry { Layout.fillWidth: true; label: "Node / machine name"; accessibleName: label; text: config.hostname; onEdited: value => config.setHostName(value) }
        }
        RowLayout {
            Layout.fillWidth: true; spacing: 22
            Entry { Layout.fillWidth: true; label: "Access code / password"; accessibleName: label; echoMode: TextInput.Password; text: config.userPassword; onEdited: value => config.setUserPassword(value) }
            Entry { Layout.fillWidth: true; label: "Confirm access code"; accessibleName: label; echoMode: TextInput.Password; text: config.userPasswordSecondary; onEdited: value => config.setUserPasswordSecondary(value) }
        }
        Text { Layout.fillWidth: true; color: "#c6a6dc"; wrapMode: Text.WordWrap; text: config.loginNameStatus || config.hostnameStatus || config.userPasswordMessage || "Enter your details to continue." }
        Item { Layout.fillHeight: true }
    }
}

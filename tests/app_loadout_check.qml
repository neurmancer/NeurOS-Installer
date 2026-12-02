import QtQuick
import QtQuick.Window
import io.calamares.core 1.0

Window {
    id: root
    width: 900; height: 650; visible: true
    signal passed()
    signal failed(string reason)
    AppLoadout { id: page; anchors.fill: parent }
    Component { id: otherPage; AppLoadout { width: 900; height: 650 } }
    function find(node, name) {
        if (node.objectName === name) return node
        for (let child of node.children) {
            let result = find(child, name)
            if (result) return result
        }
        return null
    }
    Timer {
        interval: 150; running: true
        onTriggered: {
            try {
            let firefox = find(page, "firefoxChoice"), dolphin = find(page, "dolphinChoice")
            if (!firefox || !dolphin || !firefox.checked || !dolphin.checked)
                throw new Error("Default selection missing")
            firefox.toggle()
            firefox.toggled()
            if (Global.value("neurosAppFirefox") !== false || Global.value("neurosAppDolphin") !== true)
                throw new Error("Changed choice not stored")
            let reloaded = otherPage.createObject(root)
            if (find(reloaded, "firefoxChoice").checked || !find(reloaded, "dolphinChoice").checked)
                throw new Error("Backtracking lost choices")
            reloaded.destroy()
            Global.insert("neurosAppFirefox", "invalid")
            let invalid = otherPage.createObject(root)
            if (invalid.selectionValid || find(invalid, "firefoxChoice").enabled)
                throw new Error("Invalid selection was accepted")
            passed()
            } catch (error) { failed(String(error)) }
            Qt.quit()
        }
    }
}

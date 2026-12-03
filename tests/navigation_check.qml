import QtQuick
import io.calamares.ui 1.0

Item {
    width: 900; height: 100
    signal passed()
    CalamaresNavigation { id: nav; anchors.fill: parent }
    function find(node, name) {
        if (node.objectName === name) return node
        for (let child of node.children) {
            let result = find(child, name)
            if (result) return result
        }
        return null
    }
    Timer {
        interval: 100; running: true
        onTriggered: {
            let back = find(nav, "neurosBack")
            let next = find(nav, "neurosNext")
            let quit = find(nav, "neurosQuit")
            if (!back || !next || !quit) throw new Error("Navigation button missing")
            if (back.text !== "Back" || next.text !== "Next" || quit.text !== "Cancel & exit")
                throw new Error("Mnemonic markers displayed incorrectly")
            if (back.enabled || next.enabled || !quit.enabled) throw new Error("Initial state ignored")
            ViewManager.nextEnabled = true
            ViewManager.backEnabled = true
            if (!next.enabled || !back.enabled) throw new Error("Enabled state ignored")
            back.clicked(); next.clicked(); quit.clicked()
            if (ViewManager.backCalls !== 1 || ViewManager.nextCalls !== 1 || ViewManager.quitCalls !== 1)
                throw new Error("Navigation was not forwarded")
            ViewManager.backAndNextVisible = false
            ViewManager.quitEnabled = false
            if (back.visible || next.visible || quit.enabled) throw new Error("Execution state ignored")
            passed()
            Qt.quit()
        }
    }
}

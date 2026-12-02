import QtQuick
import QtQuick.Window
import io.calamares.core 1.0

Window {
    width: 900; height: 650
    visible: true
    signal passed()
    ListModel {
        id: summaries
        ListElement { title: "Storage"; message: "Erase <strong>/dev/vda</strong><br/>Create ext4 root and EFI partition" }
        ListElement { title: "Identity"; message: "User: neuro" }
    }
    QtObject { id: config; property var summaryModel: summaries }
    Summary { id: page; anchors.fill: parent }
    function collect(node, name) {
        let found = []
        if (node.objectName === name) found.push(node.text)
        for (let child of node.children) found = found.concat(collect(child, name))
        return found
    }
    Timer {
        interval: 150; running: true
        onTriggered: {
            let messages = collect(page, "summaryMessage")
            let titles = collect(page, "summaryTitle")
            let identity = collect(page, "identitySummary")
            let location = collect(page, "locationSummary")
            let applications = collect(page, "applicationSummary")
            if (titles.indexOf("Storage") < 0 || titles.indexOf("Identity") < 0 ||
                !messages.some(m => m.indexOf("/dev/vda") >= 0 && m.indexOf("ext4") >= 0) ||
                !identity.some(m => m.indexOf("neuro @ node") >= 0) ||
                !location.some(m => m.indexOf("Europe/Istanbul") >= 0) ||
                !applications.some(m => m.indexOf("Firefox: included") >= 0 && m.indexOf("Dolphin: not included") >= 0))
                throw new Error("Disk operations or account summary missing")
            Global.setSelection(false, true)
            Qt.callLater(function() {
                applications = collect(page, "applicationSummary")
                if (!applications.some(m => m.indexOf("Firefox: not included") >= 0 && m.indexOf("Dolphin: included") >= 0))
                    throw new Error("Application choices did not update")
                passed()
                Qt.quit()
            })
        }
    }
}

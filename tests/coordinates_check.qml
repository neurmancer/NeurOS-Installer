import QtQuick
import QtQuick.Controls
import QtQuick.Window

Window {
    id: win
    width: 900; height: 700; visible: true
    ListModel { id: regions; ListElement { name: "Africa"; key: "Africa" } ListElement { name: "America"; key: "America" } ListElement { name: "Europe"; key: "Europe" } }
    ListModel {
        id: zones
        property string region: ""
        onRegionChanged: {
            clear()
            if (region === "America") append({name: "New York", key: "New_York"})
            if (region === "Europe") append({name: "Istanbul", key: "Istanbul"})
        }
    }
    QtObject {
        id: config
        property var supportedLocales: ["aa_DJ.UTF-8", "en_US.UTF-8", "tr_TR.UTF-8"]
        property string currentLanguageCode: "en_US.UTF-8"
        property string currentLCCode: "C"
        signal currentLCStatusChanged()
        property string currentTimezoneCode: ""
        property string currentTimezoneName: currentTimezoneCode
        property var regionModel: regions
        property var regionalZonesModel: zones
        function setCurrentLocation(region, zone) { currentTimezoneCode = region + "/" + zone }
    }
    Coordinates { id: page; anchors.fill: parent }
    Timer { interval: 100; running: true; onTriggered: config.currentTimezoneCode = "America/New_York" }
    function findChild(node, name) {
        if (node.objectName === name) return node
        if (node.children) for (let c of node.children) { let f = findChild(c, name); if (f) return f }
        return null
    }
    Timer {
        interval: 400; running: true
        onTriggered: {
            let r=win.findChild(page, "regionSelect"), z=win.findChild(page, "zoneSelect"), l=win.findChild(page, "languageSelect"), f=win.findChild(page, "formatsSelect")
            if (!r || !z || !l || !f) { console.error("control missing"); Qt.exit(1); return }
            if (r.currentValue !== "America" || z.currentValue !== "New_York" || l.currentText !== "en_US.UTF-8" || f.displayText !== "C") {
                console.error("initial selection mismatch",r.currentValue,z.currentValue,l.currentText,f.displayText); Qt.exit(1); return
            }
            r.currentIndex=2; r.activated(2)
            Qt.callLater(function() {
                if (config.currentTimezoneCode !== "Europe/Istanbul" || r.currentValue !== "Europe" || z.currentValue !== "Istanbul") {
                    console.error("changed selection mismatch",config.currentTimezoneCode,r.currentValue,z.currentValue); Qt.exit(1); return
                }
                console.log("PASS: delayed location and user selection remain synchronized")
                Qt.quit()
            })
        }
    }
}

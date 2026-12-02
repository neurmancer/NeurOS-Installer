import QtQuick

Item {
    width: 900; height: 650
    signal passed()
    QtObject {
        id: config
        property string fullName: ""
        property string loginName: ""
        property string hostname: "neuros"
        property string userPassword: ""
        property string userPasswordSecondary: ""
        property string loginNameStatus: ""
        property string hostnameStatus: ""
        property string userPasswordMessage: ""
        function setFullName(v) { fullName = v }
        function setLoginName(v) { loginName = v }
        function setHostName(v) { hostname = v }
        function setUserPassword(v) { userPassword = v }
        function setUserPasswordSecondary(v) { userPasswordSecondary = v }
    }
    Identity { id: page; anchors.fill: parent }
    function find(node, name) {
        if (node.objectName === name) return node
        for (let child of node.children) {
            let result = find(child, name)
            if (result) return result
        }
        return null
    }
    function edit(name, value) {
        let field = find(page, name)
        if (!field) throw new Error("Missing field " + name)
        field.text = value
        field.textEdited()
    }
    Timer {
        interval: 100; running: true
        onTriggered: {
            edit("Your name", "Neuro User")
            edit("Handle / username", "neuro")
            edit("Node / machine name", "neuros-test")
            edit("Access code / password", "test-password")
            edit("Confirm access code", "test-password")
            if (config.fullName !== "Neuro User" || config.loginName !== "neuro" ||
                config.hostname !== "neuros-test" || config.userPassword !== "test-password" ||
                config.userPasswordSecondary !== "test-password") throw new Error("Config was not updated")
            edit("Confirm access code", "")
            if (config.userPasswordSecondary !== "") throw new Error("Password confirmation was not cleared")
            passed()
            Qt.quit()
        }
    }
}

import QtQuick
import QtQuick.Window

Window {
    width: 800; height: 520; visible: true
    QtObject {
        id: config
        objectName: "testConfig"
        property string fullName: ""
        property string loginName: ""
        property string hostname: "neuros"
        property string userPassword: ""
        property string userPasswordSecondary: ""
        property string loginNameStatus: ""
        property string hostnameStatus: ""
        property string userPasswordMessage: userPassword === userPasswordSecondary ? "" : "Passwords do not match"
        function setFullName(v) { fullName = v }
        function setLoginName(v) { loginName = v }
        function setHostName(v) { hostname = v }
        function setUserPassword(v) { userPassword = v }
        function setUserPasswordSecondary(v) { userPasswordSecondary = v }
    }
    Identity { objectName: "identityPage"; anchors.fill: parent }
}

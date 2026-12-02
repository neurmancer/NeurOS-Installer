#include <QGuiApplication>
#include <QQmlComponent>
#include <QQmlContext>
#include <QQmlEngine>
#include <QVariant>
#include <QtQml>
#include <libcalamares/GlobalStorage.h>

int main(int argc, char** argv)
{
    if (argc != 2) return 3;
    QGuiApplication app(argc, argv);
    Calamares::GlobalStorage storage;
    qmlRegisterSingletonInstance("io.calamares.core", 1, 0, "Global", &storage);
    QQmlEngine engine;
    engine.rootContext()->setContextProperty("Global", &storage);
    QQmlComponent component(&engine);
    component.setData("import QtQml\nQtObject { Component.onCompleted: { "
                      "Global.insert('neurosAppFirefox', true); "
                      "Global.insert('neurosAppDolphin', false); } }", QUrl());
    QObject* object = component.create();
    if (!object) return 1;
    const QVariant firefox = storage.value("neurosAppFirefox");
    const QVariant dolphin = storage.value("neurosAppDolphin");
    delete object;
    if (firefox.typeId() != QMetaType::Bool || !firefox.toBool() ||
        dolphin.typeId() != QMetaType::Bool || dolphin.toBool()) return 2;

    QQmlComponent configComponent(&engine);
    configComponent.setData("import QtQml\nQtObject { property var summaryModel: [] }", QUrl());
    QObject* config = configComponent.create();
    if (!config) return 4;
    engine.rootContext()->setContextProperty("config", config);
    QQmlComponent summaryComponent(&engine, QUrl::fromLocalFile(QString::fromLocal8Bit(argv[1])));
    QObject* summary = summaryComponent.create();
    if (!summary) return 5;
    // GlobalStorage emits changed() while its write mutex is held. A direct
    // summary read from that signal deadlocks here; the caller has a timeout.
    storage.insert("neurosAppFirefox", false);
    storage.insert("neurosAppDolphin", true);
    QCoreApplication::processEvents();
    const QString apps = summary->property("applications").toString();
    const bool updated = apps.contains("Firefox: not included") && apps.contains("Dolphin: included");
    delete summary;
    delete config;
    return updated ? 0 : 6;
}

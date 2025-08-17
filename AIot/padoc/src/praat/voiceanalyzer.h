#pragma once
#include <QObject>
#include <QProcess>

class VoiceAnalyzer : public QObject
{
    Q_OBJECT
public:
    explicit VoiceAnalyzer(QObject *parent = nullptr);
    Q_INVOKABLE void analyze(const QString &audioFilePath);
    Q_INVOKABLE void analyze(const QStringList &audioFilePaths);

signals:
    void analysisCompleted(QVariantMap result);
    void analysisFailed(const QString &error);

private slots:
    void onProcessFinished(int exitCode, QProcess::ExitStatus exitStatus);

private:
    QProcess *m_process;
};

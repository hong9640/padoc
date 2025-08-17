#ifndef AI_UTILS_H
#define AI_UTILS_H

#include <QObject>
#include <QString>

class AiUtils : public QObject
{
    Q_OBJECT
public:
    explicit AiUtils(QObject *parent = nullptr);
    Q_INVOKABLE QString runAiInference(const QString &wavPath);

signals:
    void inferenceResultReady(const QString &result);
};

#endif // AI_UTILS_H

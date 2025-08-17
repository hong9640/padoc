#pragma once

#include <QObject>
#include <QVariantList>
#include <QStringList>

class RadarChartViewModel : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QVariantList radarValues READ radarValues NOTIFY radarValuesChanged)
    Q_PROPERTY(QStringList axisLabels READ axisLabels NOTIFY axisLabelsChanged)

public:
    explicit RadarChartViewModel(QObject* parent = nullptr);

    QVariantList radarValues() const;
    QStringList axisLabels() const;

    Q_INVOKABLE void fetchData(); // 백엔드에서 값 갱신

signals:
    void radarValuesChanged();
    void axisLabelsChanged();

private:
    QVariantList m_radarValues;
    QStringList m_axisLabels;
};

#pragma once
#include <QVector>
#include <QXYSeries>
#include <QPointF>
#include <QList>

class WaveformProcessor {
public:
    explicit WaveformProcessor(QXYSeries* series, int sampleCount)
        : m_series(series), m_sampleCount(sampleCount) {}

    void updateWaveform(const QVector<qreal>& samples) {
        QList<QPointF> points;
        points.reserve(samples.size());
        for (int i = 0; i < samples.size(); ++i)
            points.append(QPointF(i, samples[i]));
        m_series->replace(points);
    }

private:
    QXYSeries* m_series;
    int m_sampleCount;
};

#include "xyseriesiodevice.h"
#include <QXYSeries>
#include <QtMath>
#include <complex>

XYSeriesIODevice::XYSeriesIODevice(QXYSeries *waveSeries,
                                   QXYSeries *dbSeries,
                                   QObject *parent)
    : QIODevice(parent),
    m_waveProcessor(waveSeries, sampleCount),
    m_dbProcessor(dbSeries, this)
{
    connect(&m_dbProcessor, &DBProcessor::newDBFrame,
            this, &XYSeriesIODevice::newDBFrame);
}

qint64 XYSeriesIODevice::readData(char*, qint64)
{
    return -1;
}

qint64 XYSeriesIODevice::writeData(const char* data, qint64 maxSize)
{
    int sampleNum = maxSize / 2;
    const qint16* pcm = reinterpret_cast<const qint16*>(data);
    for (int i = 0; i < sampleNum; ++i){
        m_accumulated.append(pcm[i]);
        //m_accumulated.append(pcm[i] / 32768.0); // -1 ~ 1 정규화
    }

    while (m_accumulated.size() >= sampleCount) {
        QVector<qreal> block = m_accumulated.mid(0, sampleCount);
        m_accumulated.remove(0, sampleCount);

        // 모듈 호출
        m_waveProcessor.updateWaveform(block);
        m_dbProcessor.updateDB(block);

    }
    return maxSize;
}

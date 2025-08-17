#include "audio_controller.h"
#include <QAudioFormat>
#include <QAudioDevice>
#include <QMediaDevices>
#include <QDebug>

void AudioController::start(QXYSeries* wave, QXYSeries* db)
{
    if (m_audioSource) return;

    // 1. 목표 장치(Brio 100)를 찾기 위한 준비
    QAudioDevice targetDevice;
    const auto availableDevices = QMediaDevices::audioInputs();
    for (const QAudioDevice &deviceInfo : availableDevices) {
        qDebug() << "Found Audio Device:" << deviceInfo.description();
        if (deviceInfo.description().contains("Brio", Qt::CaseInsensitive)) {
            targetDevice = deviceInfo;
            qInfo() << ">>> Target device 'Brio 100' found!";
            break; // Brio를 찾았으면 반복 중단
        }
    }

    // 2. Brio 100을 찾지 못했을 경우, 기본 장치를 사용하거나 오류 처리
    if (targetDevice.isNull()) {
        qWarning() << "Brio 100 not found! Falling back to default audio input.";
        targetDevice = QMediaDevices::defaultAudioInput();
        if (targetDevice.isNull()) {
            qCritical() << "No audio input device found at all!";
            return;
        }
    }

    QAudioFormat format;
    format.setSampleRate(48000);
    format.setChannelCount(1);
    format.setSampleFormat(QAudioFormat::Int16);

    m_audioSource = new QAudioSource(targetDevice, format, this);
    m_device = new XYSeriesIODevice(wave, db, this);
    m_device->open(QIODevice::WriteOnly);

    connect(m_device, &XYSeriesIODevice::newDBFrame,
            this, &AudioController::dbFrameUpdated);

    m_audioSource->setBufferSize(9600);
    m_audioSource->start(m_device);

    m_isRecording = true;
    emit isRecordingChanged();
    qDebug() << "Audio recording started";
}

void AudioController::stop()
{
    if (!m_audioSource) return;

    m_audioSource->stop();
    m_device->close();

    m_audioSource->deleteLater();
    m_device->deleteLater();

    m_audioSource = nullptr;
    m_device = nullptr;

    m_isRecording = false;
    emit isRecordingChanged();
    qDebug() << "Audio recording stopped";
}

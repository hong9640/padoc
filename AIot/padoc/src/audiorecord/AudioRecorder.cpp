#include "AudioRecorder.h"
#include <QAudioDevice>
#include <QMediaDevices>
#include <QUrl>
#include <QDebug>
#include <QDir>
#include <QStandardPaths>
#include <QMediaFormat>

AudioRecorder::AudioRecorder(QObject* parent)
    : QObject(parent)
{
    // 1. 목표 장치(Brio)를 찾기 위한 준비 (첫 번째 코드에서 가져옴)
    QAudioDevice targetDevice;
    const auto availableDevices = QMediaDevices::audioInputs();
    for (const QAudioDevice &deviceInfo : availableDevices) {
        qDebug() << "Found Audio Device:" << deviceInfo.description();
        // 장치 설명에 "Brio"가 포함되어 있는지 확인 (대소문자 무시)
        if (deviceInfo.description().contains("Brio", Qt::CaseInsensitive)) {
            targetDevice = deviceInfo;
            qInfo() << ">>> Target device 'Brio' found!";
            break; // Brio를 찾았으면 반복 중단
        }
    }

    // 2. Brio를 찾지 못했을 경우, 기본 장치로 대체 (첫 번째 코드에서 가져옴)
    if (targetDevice.isNull()) {
        qWarning() << "Brio device not found! Falling back to default audio input.";
        targetDevice = QMediaDevices::defaultAudioInput();
        if (targetDevice.isNull()) {
            qCritical() << "No audio input device found at all!";
            return; // 어떤 장치도 찾을 수 없으면 함수 종료
        }
    }

    m_audioInput = new QAudioInput(targetDevice, this);
    m_mediaRecorder = new QMediaRecorder(this);

    // CaptureSession 연결
    m_captureSession.setAudioInput(m_audioInput);
    m_captureSession.setRecorder(m_mediaRecorder);

    // ✅ MediaFormat 설정 (WAV + PCM)
    QMediaFormat format;
    format.setFileFormat(QMediaFormat::Wave);
    format.setAudioCodec(QMediaFormat::AudioCodec::Unspecified); // 기본 PCM
    m_mediaRecorder->setMediaFormat(format);

    // 상태 변경 감지
    connect(m_mediaRecorder, &QMediaRecorder::recorderStateChanged,
            this, [this](QMediaRecorder::RecorderState state) {
                bool now = (state == QMediaRecorder::RecordingState);
                if (now != m_recording) {
                    m_recording = now;
                    emit recordingChanged(m_recording);
                }
            });
}

void AudioRecorder::startRecording(const QString &filePath)
{
    // filePath를 무시하고 자동으로 순차 파일명 생성
    QString dirPath = QStandardPaths::writableLocation(QStandardPaths::HomeLocation)
                      + "/audio_test";
    QDir dir(dirPath);
    if (!dir.exists())
        dir.mkpath(".");

    // 기존 파일 목록 조회
    QStringList files = dir.entryList(QStringList() << "Audio_*.wav", QDir::Files, QDir::Name);

    int maxIndex = 0;
    for (const QString &file : files) {
        QString base = file;
        base.remove("Audio_");
        base.remove(".wav");
        bool ok;
        int num = base.toInt(&ok);
        if (ok && num > maxIndex)
            maxIndex = num;
    }

    int nextIndex = maxIndex + 1;
    QString filename = QString("%1/Audio_%2.wav")
                           .arg(dirPath)
                           .arg(nextIndex, 3, 10, QChar('0'));  // 3자리 001 형식

    // 녹음 시작
    m_mediaRecorder->setOutputLocation(QUrl::fromLocalFile(filename));
    m_mediaRecorder->record();

    qDebug() << "Recording to:" << filename;

    m_lastSavedFilePath = filename;
}

void AudioRecorder::stopRecording()
{
    m_mediaRecorder->stop();
}

void AudioRecorder::clearAudioFolder()
{
    // AudioRecorder와 동일한 경로를 사용해야 합니다.
    QString dirPath = QStandardPaths::writableLocation(QStandardPaths::HomeLocation)
                      + "/audio_test";

    QDir dir(dirPath);

    // 폴더가 존재하지 않으면 아무 작업도 하지 않음
    if (!dir.exists()) {
        qDebug() << "Directory not found:" << dirPath;
        return;
    }

    qDebug() << "Clearing all files in:" << dirPath;

    // 폴더 내의 모든 파일 목록을 가져옴 (하위 폴더는 제외)
    // QDir::Files 플래그는 파일만 대상으로 함
    QStringList files = dir.entryList(QDir::Files);
    for (const QString &file : files) {
        // 각 파일을 삭제
        if (dir.remove(file)) {
            qDebug() << "  - Removed:" << file;
        } else {
            qWarning() << "  - Failed to remove:" << file;
        }
    }
}

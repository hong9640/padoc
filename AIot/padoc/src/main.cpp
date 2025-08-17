#include <QQmlApplicationEngine>
#include <QFontDatabase>
#include <QApplication>
#include <QQmlContext>
#include <QWindow>
#include <QDebug>
#include <QFont>
#include <QDir>

#include "praat/voiceanalyzer.h"
#include "backend/loginmanager.h"
#include "backend/scoresend.h"
#include "backend/audioupload.h"
#include "audio/audio_controller.h"
#include "audiorecord/AudioRecorder.h"
#include "score1/scorecalculator.h"
#include "ai/ai_utils.h"
#include "ultrasound/ultrasoundcontroller.h"

static QString loadAppFont(const QString& qrcPath) {
    int id = QFontDatabase::addApplicationFont(qrcPath);
    if (id < 0) {
        qWarning() << "Failed to load font:" << qrcPath;
        return {};
    }
    const QStringList families = QFontDatabase::applicationFontFamilies(id);
    if (families.isEmpty()) {
        qWarning() << "No families in font:" << qrcPath;
        return {};
    }
    return families.first(); // 실제 패밀리명(파일명과 다를 수 있음)
}

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);

    // ========== 폰트 전역 설정 (나눔고딕) ==========
    // 리소스에서 폰트 로드
    QString family = loadAppFont(":/resource/fonts/PretendardVariable.ttf");

    // 굵기별로 여러 개를 올려두면 weight 전환 가능 -> 추후 개선 예정
    loadAppFont(":/resource/fonts/PretendardVariable.ttf");
    // loadAppFont(":/fonts/fonts/Pretendard-SemiBold.ttf");

    // 애플리케이션 기본 폰트로 설정
    if (!family.isEmpty()) {
        QFont f(family);
        f.setPixelSize(16); // 픽셀 기준을 쓰고 싶다면 이쪽
        app.setFont(f);
        qDebug() << "Global UI font set to:" << f.family();
    }
    // ========== 폰트 전역 설정 (나눔고딕) ==========

    QQmlApplicationEngine engine;

    // START DEBUG =====
    QDir dir(":/qml");
    qDebug() << "Listing contents of QRC:/qml/";
    for (const auto &entry : dir.entryList(QDir::Files | QDir::Dirs))
        qDebug() << " - " << entry;
    QDir resDir(":/res");
    qDebug() << "QRC:/res contains:";
    for (const auto &entry : resDir.entryList(QDir::Files | QDir::Dirs))
        qDebug() << " - " << entry;
    // END DEBUG =====

    // LoginManager 등록 =======
    // QML에서 LoginManager라는 이름으로 사용 가능하도록 등록
    LoginManager loginManager;
    engine.rootContext()->setContextProperty("loginManager", &loginManager);
    // LoginManager 끝 =========
    
    // AudioController 등록 ========
    AudioController audioController;
    engine.rootContext()->setContextProperty("audioController", &audioController);
    // AudioController 끝 ========

    // AudioRecorder 등록 =======
    AudioRecorder audioRecorder;
    engine.rootContext()->setContextProperty("audioRecorder", &audioRecorder);
    // AudioRecorder 끝 =======

    // ScoreCalculator 등록 =======
    ScoreCalculator scoreCalculator;
    engine.rootContext()->setContextProperty("scoreCalculator", &scoreCalculator);

    // ScoreSend 등록 =======
    ScoreSend scoreSend;
    engine.rootContext()->setContextProperty("scoreSend", &scoreSend);

    // AudioUpload 등록 =======
    AudioUpload audioUpload;
    engine.rootContext()->setContextProperty("audioUpload", &audioUpload);

    // AiUtils 등록 ======
    AiUtils aiUtils;
    engine.rootContext()->setContextProperty("aiUtils", &aiUtils);
    // AiUtils 끝 ======

    // VoiceAnalyzer 등록 =====
    VoiceAnalyzer voiceAnalyzer;
    engine.rootContext()->setContextProperty("voiceAnalyzer", &voiceAnalyzer);
    // VoiceAnalyzer 끝 =====
    
    // UltrasoundController 등록 =====
    UltrasoundController ultrasoundController;
    engine.rootContext()->setContextProperty("ultrasoundController", &ultrasoundController);
    // UltrasoundController 끝 =====

    QObject::connect(
        &engine,
        &QQmlApplicationEngine::objectCreationFailed,
        &app,
        []() { QCoreApplication::exit(-1); },
        Qt::QueuedConnection);

    qDebug() << "QML loading start";
    engine.load(QUrl("qrc:/qml/Main.qml"));
    qDebug() << "QML loaded";

    // // ==========================================================
    // // ===== 전체 화면 및 상단 바 제거 코드 적용 (QML용) ======
    // // ==========================================================

    // // QML 로딩이 실패했거나, 로드된 객체가 없으면 종료
    // if (engine.rootObjects().isEmpty()) {
    //     qDebug() << "Error: Failed to load QML or no root objects found.";
    //     return -1;
    // }

    // // QML 엔진이 생성한 최상위 객체(보통 메인 윈도우)를 가져옵니다.
    // QObject *topLevelObject = engine.rootObjects().first();
    // QWindow *mainWindow = qobject_cast<QWindow*>(topLevelObject);

    // // 메인 객체가 윈도우가 아니면 오류 처리
    // if (!mainWindow) {
    //     qDebug() << "Error: The root QML object is not a QWindow.";
    //     return -1;
    // }

    // // X11 환경에서 윈도우 매니저의 제어를 받지 않도록 플래그를 설정합니다.
    // mainWindow->setFlags(mainWindow->flags() | Qt::X11BypassWindowManagerHint);

    // // 창을 전체 화면으로 표시합니다.
    // mainWindow->showFullScreen();

    // // ==========================================================

    return app.exec();
}

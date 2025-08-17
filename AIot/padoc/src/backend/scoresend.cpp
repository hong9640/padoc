#include <QJsonObject>
#include <QJsonDocument>
#include "scoresend.h"
#include <string>

ScoreSend::ScoreSend() {}

void ScoreSend::send(int score, int progress, const QString &token) {

    std::string levels[10] = {"level 1", "level 2", "level 3", "level 4", "level 5", "level 6", "level 7", "level 8", "level 9", "level 10"};
    QString progressString;

    if (progress >= 1 && progress <= 10) {
        progressString = QString::fromStdString(levels[progress-1]);
    } else {
        progressString = "level 1"; // 예외 처리
    }
    QJsonObject json;
    json["avg_score"] = score/progress;
    json["progress"] = progressString;

    QNetworkRequest request(QUrl("https://i13a106.p.ssafy.io/api/training/advanced"));
    request.setRawHeader("Authorization", ("Bearer " + token).toUtf8());
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");

    QByteArray body = QJsonDocument(json).toJson();

    // POST 요청
    QNetworkReply *reply = m_networkManager.post(request, body);
    // 응답 처리 슬롯 연결
    connect(reply, &QNetworkReply::finished, this, [this, reply](){
        onScoreReply(reply);
    });
}

void ScoreSend::onScoreReply(QNetworkReply *reply) {
    QByteArray response = reply->readAll();
    int status = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();

    if (status == 200) {
        // 성공
        QJsonDocument doc = QJsonDocument::fromJson(response);
        QString msg = doc.object().value("message").toString();
        emit sendSuccess(msg);
    } else {
        // 실패
        QString msg = QString::fromUtf8(response);
        emit sendFailed(msg);
    }

    reply->deleteLater();
}

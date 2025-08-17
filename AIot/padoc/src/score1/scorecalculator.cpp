#include "scorecalculator.h"
#include <QtCharts/QLineSeries> // at(), count() 등 사용을 위해 포함
#include <QPointF>
#include <QtMath> // qAbs() 사용
#include <QDebug>

ScoreCalculator::ScoreCalculator(QObject *parent) : QObject(parent) {}

int ScoreCalculator::calculateScoreUD(QAbstractSeries *series, int updown)
{
    // 1. 유효성 검사
    if (!series) {
        qWarning() << "Error: Series is null.";
        return -1; // 에러 코드로 -1 반환
    }

    // QLineSeries로 캐스팅하여 포인트에 접근
    auto *lineSeries = static_cast<QLineSeries*>(series);

    const int startIndex = 10;
    const int endIndex = lineSeries->count() - 10;
    const int validCount = endIndex - startIndex;

    if (validCount < 10) {
        qDebug() << "Data is not sufficient to calculate score.";
        return 0; // 데이터 부족 코드로 -2 반환
    }

    // 2. Slope 계산
    qreal sumX = 0;
    qreal sumY = 0;
    qreal sumXY = 0;
    qreal sumXX = 0;

    for (int i = startIndex; i < endIndex; ++i) {
        QPointF p = lineSeries->at(i);
        qreal x = p.x();
        qreal y = p.y();

        sumX += x;
        sumY += y;
        sumXY += x * y;
        sumXX += x * x;
    }

    qreal numerator = validCount * sumXY - sumX * sumY;
    qreal denominator = validCount * sumXX - sumX * sumX;
    qreal slope = ((denominator != 0) ? numerator / denominator : 0) * updown;
    qDebug() << "Calculated slope:" << slope;

    // 3. 평균 변화량(avgDiff) 계산
    // *** 참고: 원본 코드의 이 부분에 버그가 있습니다. (k를 써야하는데 i를 사용) ***
    // *** 버그를 수정한 코드로 작성했습니다. ***
    qreal totalDiff = 0;
    for (int k = startIndex + 1; k < endIndex; ++k) {
        qreal prev = lineSeries->at(k - 1).y(); // k-1 사용
        qreal curr = lineSeries->at(k).y();     // k 사용
        totalDiff += qAbs(curr - prev);
    }
    qreal avgDiff = (validCount > 1) ? totalDiff / (validCount - 1) : 0;
    qDebug() << "Average difference (avgDiff):" << avgDiff;

    // 4. 최대 dBFS 값 찾기
    qreal maxvoice = -120.0;
    for (int j = startIndex; j < endIndex; ++j) {
        qreal dby = lineSeries->at(j).y();
        if (dby > maxvoice)
            maxvoice = dby;
    }
    qDebug() << "Max dBFS:" << maxvoice;

    // 5. 점수 계산
    int s_slope = 0;
    int s_diff = 0;
    int s_max = 0;

    if (slope >= 0.2) s_slope = 40;
    else if (slope >= 0.05) s_slope = 30;
    else if (slope >= 0.005) s_slope = 20;
    else s_slope = 10;

    if (avgDiff <= 1) s_diff += 30;
    else if (avgDiff <= 1.5) s_diff += 20;
    else s_diff += 10;

    if (maxvoice >= -20) s_max += 30;
    else if (maxvoice >= -30) s_max += 20;
    else s_diff += 10;

    qDebug() << "Slope: " << s_slope << "Diff: " << s_diff << "Max: " << s_max;
    qDebug() << "Final Score:" << s_slope + s_diff + s_max;

    return s_slope + s_diff + s_max;
}

int ScoreCalculator::calculateScoreMaxdB(QAbstractSeries *series, int bigsmall)
{
    // 1. 유효성 검사
    if (!series) {
        qWarning() << "Error: Series is null.";
        return -1; // 에러 코드로 -1 반환
    }

    // QLineSeries로 캐스팅하여 포인트에 접근
    auto *lineSeries = static_cast<QLineSeries*>(series);

    const int startIndex = 1;
    const int endIndex = lineSeries->count()-1;

    // dBFS 값 찾기
    qreal maxvoice = -120.0;
    for (int j = startIndex; j < endIndex; ++j) {
        qreal dby = lineSeries->at(j).y();
        if (dby > maxvoice)
            maxvoice = dby;
    }
    qDebug() << "Max dBFS:" << maxvoice;

    // 결과 반환
    if(bigsmall == 1){
        if(maxvoice >= -25) {
            qDebug() << "OK";
            return 1;
        }
        else {
            qDebug() << "NO";
            return 0;
        }
    }
    else{
        if(maxvoice < -25) {
            qDebug() << "OK";
            return 1;
        }
        else {
            qDebug() << "NO";
            return 0;
        }
    }

    qDebug() << "Error";
    return 0;
}

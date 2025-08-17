#ifndef SCORECALCULATOR_H
#define SCORECALCULATOR_H

#include <QObject>
#include <QtCharts/QAbstractSeries> // QLineSeries의 부모 클래스

class ScoreCalculator : public QObject
{
    Q_OBJECT
public:
    explicit ScoreCalculator(QObject *parent = nullptr);

    // 점수(int)를 반환하도록 선언합니다.
    Q_INVOKABLE int calculateScoreUD(QAbstractSeries *series, int updown);
    Q_INVOKABLE int calculateScoreMaxdB(QAbstractSeries *series, int bigsmall);
};

#endif // SCORECALCULATOR_H

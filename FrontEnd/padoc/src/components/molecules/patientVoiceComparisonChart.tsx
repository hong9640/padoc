'use client';

import React, { useState, useMemo } from 'react';
import { format, parseISO } from 'date-fns';
import { VoiceData } from '@/store/patientTrainingInformationStore';
import RadarChart from '@/components/atoms/radarChart';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

interface PatientVoiceComparisonChartProps {
  data: VoiceData[];
}

export default function PatientVoiceComparisonChart({ data }: PatientVoiceComparisonChartProps) {
  const [selectedData1Index, setSelectedData1Index] = useState<number>(0);
  const [selectedData2Index, setSelectedData2Index] = useState<number>(-1); // -1은 비교하지 않음을 의미

  // 데이터가 2개 이상일 때만 비교 가능
  const canCompare = data.length >= 2;

  // 선택된 데이터들
  const selectedData1 = data[selectedData1Index];
  const selectedData2 = canCompare && selectedData2Index >= 0 ? data[selectedData2Index] : undefined;

  // 데이터 옵션들 (시간순으로 정렬)
  const dataOptions = useMemo(() => {
    const options = data.map((item, index) => ({
      index,
      label: (() => {
        try {
          return format(parseISO(item.created_at), 'MM/dd HH:mm');
        } catch (error) {
          console.error('날짜 표시 오류:', item.created_at, error);
          return `데이터 ${index + 1}`;
        }
      })(),
      data: item
    }));

    // 비교하지 않음 옵션을 맨 위에 추가
    if (canCompare) {
      options.unshift({
        index: -1,
        label: '비교하지 않음',
        data: null
      });
    }

    return options;
  }, [data, canCompare]);

  // 데이터 선택 핸들러
  const handleData1Change = (index: number) => {
    setSelectedData1Index(index);
    // data2가 data1과 같아지지 않도록 조정 (비교하지 않음이 아닌 경우에만)
    if (index === selectedData2Index && canCompare && selectedData2Index >= 0) {
      setSelectedData2Index(-1); // 비교하지 않음으로 설정
    }
  };

  const handleData2Change = (index: number) => {
    setSelectedData2Index(index);
    // data1이 data2와 같아지지 않도록 조정 (비교하지 않음이 아닌 경우에만)
    if (index === selectedData1Index && canCompare && index >= 0) {
      setSelectedData1Index(index === 0 ? 1 : 0);
    }
  };

  // recording_type에 따른 차트 렌더링
  const renderChart = () => {
    if (selectedData1.recording_type === 'voice_ah') {
      return (
        <div className="flex justify-center">
          <div className="w-full max-w-md">
            <RadarChart 
              data1={selectedData1} 
              data2={canCompare ? selectedData2 : undefined} 
            />
          </div>
        </div>
      );
    } else if (selectedData1.recording_type === 'voice_sentence') {
      return renderSentenceChart();
    } else {
      return (
        <div className="text-center py-8 text-gray-500">
          지원하지 않는 recording_type입니다: {selectedData1.recording_type}
        </div>
      );
    }
  };

  // sentence 차트 렌더링
  const renderSentenceChart = () => {
    if (!selectedData1.sentence_features?.sampling_data?.data_points) {
      return (
        <div className="text-center py-8 text-gray-500">
          sampling_data가 없습니다.
        </div>
      );
    }

    const dataPoints = selectedData1.sentence_features.sampling_data.data_points;
    
    // 데이터 포인트가 배열인지 확인
    if (!Array.isArray(dataPoints)) {
      return (
        <div className="text-center py-8 text-gray-500">
          data_points가 배열이 아닙니다.
        </div>
      );
    }

    const chartData = {
      labels: dataPoints.map((_, index) => `포인트 ${index + 1}`),
      datasets: [
        {
          label: 'Energy',
          data: dataPoints.map(point => point.energy || point.energe), // 오타 대응
          borderColor: 'rgb(75, 192, 192)',
          backgroundColor: 'rgba(75, 192, 192, 0.5)',
          yAxisID: 'y',
        },
        {
          label: 'Frequency',
          data: dataPoints.map(point => point.frequency),
          borderColor: 'rgb(255, 99, 132)',
          backgroundColor: 'rgba(255, 99, 132, 0.5)',
          yAxisID: 'y1',
        }
      ]
    };

    const options = {
      responsive: true,
      interaction: {
        mode: 'index' as const,
        intersect: false,
      },
      stacked: false,
      plugins: {
        title: {
          display: true,
          text: 'Energy & Frequency Over Time'
        },
        legend: {
          position: 'top' as const,
        },
      },
      scales: {
        y: {
          type: 'linear' as const,
          display: true,
          position: 'left' as const,
          title: {
            display: true,
            text: 'Energy'
          }
        },
        y1: {
          type: 'linear' as const,
          display: true,
          position: 'right' as const,
          title: {
            display: true,
            text: 'Frequency'
          },
          grid: {
            drawOnChartArea: false,
          },
        },
      },
    };

    return (
      <div className="w-full max-w-4xl mx-auto">
        <Line data={chartData} options={options} />
      </div>
    );
  };

  if (data.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        데이터가 없습니다.
      </div>
    );
  }

  return (
    <div className="w-full max-w-4xl mx-auto p-4">
      {/* 데이터 선택 컨트롤 */}
      <div className="mb-6 p-4 bg-gray-50 rounded-lg">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">비교 데이터 선택</h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* 첫 번째 데이터 선택 */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              첫 번째 데이터 (파란색)
            </label>
            <select
              value={selectedData1Index}
              onChange={(e) => handleData1Change(Number(e.target.value))}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              {dataOptions.map((option) => (
                <option key={option.index} value={option.index}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          {/* 두 번째 데이터 선택 */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              두 번째 데이터 (빨간색) {!canCompare && '(비교 불가)'}
            </label>
            <select
              value={selectedData2Index}
              onChange={(e) => handleData2Change(Number(e.target.value))}
              disabled={!canCompare}
              className={`w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${
                !canCompare ? 'bg-gray-100 cursor-not-allowed' : ''
              }`}
            >
              {dataOptions.map((option) => (
                <option key={option.index} value={option.index}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* 선택된 데이터 정보 */}
        <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div className="p-3 bg-blue-50 rounded-lg">
            <span className="font-medium text-blue-800">첫 번째 데이터:</span>
            <br />
            {(() => {
              try {
                return format(parseISO(selectedData1.created_at), 'yyyy년 MM월 dd일 HH:mm');
              } catch (error) {
                return '날짜 정보 없음';
              }
            })()}
            <br />
            <span className="text-xs text-gray-600">
              Type: {selectedData1.recording_type}
            </span>
          </div>
          
          {canCompare && selectedData2Index >= 0 && selectedData2 && (
            <div className="p-3 bg-red-50 rounded-lg">
              <span className="font-medium text-red-800">두 번째 데이터:</span>
              <br />
              {(() => {
                try {
                  return format(parseISO(selectedData2.created_at), 'yyyy년 MM월 dd일 HH:mm');
                } catch (error) {
                  return '날짜 정보 없음';
                }
              })()}
              <br />
              <span className="text-xs text-gray-600">
                Type: {selectedData2.recording_type}
              </span>
            </div>
          )}

          {canCompare && selectedData2Index === -1 && (
            <div className="p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-800">두 번째 데이터:</span>
              <br />
              비교하지 않음
            </div>
          )}
        </div>
      </div>

      {/* 차트 렌더링 */}
      {renderChart()}

      {/* 비교 설명 */}
      {canCompare && selectedData2Index >= 0 && selectedData2 && (
        <div className="mt-6 p-4 bg-blue-50 rounded-lg">
          <h4 className="text-lg font-semibold mb-2 text-blue-800">비교 설명</h4>
          <div className="text-sm text-blue-700">
            <p>• <strong>파란색</strong>: 첫 번째 선택된 데이터</p>
            <p>• <strong>빨간색</strong>: 두 번째 선택된 데이터</p>
            <p>• 차트에서 두 데이터의 차이점을 시각적으로 비교할 수 있습니다.</p>
          </div>
        </div>
      )}

      {canCompare && selectedData2Index === -1 && (
        <div className="mt-6 p-4 bg-green-50 rounded-lg">
          <h4 className="text-lg font-semibold mb-2 text-green-800">단일 데이터 표시</h4>
          <div className="text-sm text-green-700">
            {selectedData1.recording_type === 'voice_ah' ? (
              <>
                <p>• <strong>파란색</strong>: 선택된 데이터</p>
                <p>• <strong>연두색 영역</strong>: 정상 범위</p>
                <p>• 정상 범위와 비교하여 현재 상태를 확인할 수 있습니다.</p>
              </>
            ) : (
              <>
                <p>• <strong>Energy (청록색)</strong>: 에너지 값</p>
                <p>• <strong>Frequency (빨간색)</strong>: 주파수 값</p>
                <p>• 시간에 따른 에너지와 주파수 변화를 확인할 수 있습니다.</p>
              </>
            )}
          </div>
        </div>
      )}

      {!canCompare && (
        <div className="mt-6 p-4 bg-yellow-50 rounded-lg">
          <h4 className="text-lg font-semibold mb-2 text-yellow-800">참고</h4>
          <div className="text-sm text-yellow-700">
            <p>• 데이터가 2개 이상일 때 비교 기능을 사용할 수 있습니다.</p>
            <p>• 현재는 첫 번째 데이터만 표시됩니다.</p>
          </div>
        </div>
      )}
    </div>
  );
}

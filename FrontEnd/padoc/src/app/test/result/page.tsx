'use client';

import { useTestStore } from "@/store/testStore"
import Link from "next/link"
import Container from "@/components/atoms/container"
import Text from "@/components/atoms/text"
import MoveButton from "@/components/atoms/moveButton"
import RadarChart from "@/components/atoms/radarChart";
import { VoiceData } from "@/store/patientTrainingInformationStore";

export default function ResultPage() {
  const answers = useTestStore((state) => state.answers);
  const yesCount = Object.values(answers).filter(answer => answer === 'yes').length;
  const voice_ah = useTestStore((state) => state.voice_ah);
  const voice_sentence = useTestStore((state) => state.voice_sentence);
  const exceedNormalCount = useTestStore((state) => state.exceedNormalCount);


  let status = "";
  let resultMent = "";
  if (yesCount > 0) {
    status = "danger";
  } else if (voice_sentence.ai_score > 50) {
    status = "danger";
  } else if (exceedNormalCount > 0) {
    status = "danger";
  } else {
    status = "good";
  }

  if (status === "danger") {
    resultMent = "저 돌팔이 의사가 사망 선고를 하네";
  } else if (status === "good") {
    resultMent = "나는 살아남은거야";
  } else {
    resultMent = "분석이 정상적으로 이루어지지 않았습니다.";
  }

  const chartData: VoiceData = {
    ah_features: voice_ah,
    sentence_features: null,
    voice_id: 0,
    patient_id: 0,
    related_voice_info_id: null,
    file_path: "",
    recording_type: "",
    created_at: "",
  };

  return (
    <div>
      분석 결과
      <Container backgroundColor="beige" borderRadius="30px" width="100%" padding="20px" border="black solid 1px">
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
          <Container backgroundColor="ivory" borderRadius="30px" width="30%" padding="20px">
            <Text> 자가 문진 결과 </Text>
            <Container backgroundColor="#113172" borderRadius="20px"><Text color="white">{yesCount}/9</Text></Container>
          </Container>
          <Container backgroundColor="ivory" borderRadius="30px" width="30%" padding="20px">
            <Text> 1차 음성 테스트 결과 </Text>
            <Container backgroundColor="#113172" borderRadius="20px"><Text color="white">
              <RadarChart data1={chartData} />
              초과 갯수 : {exceedNormalCount}
              </Text></Container>
          </Container>
          <Container backgroundColor="ivory" borderRadius="30px" width="30%" padding="20px">
            <Text> 2차 음성 테스트 결과 </Text>
            <Container backgroundColor="#113172" borderRadius="20px"><Text color="white">ai분석 결과, 의심도 : {voice_sentence.ai_score}%</Text></Container>
          </Container>
        </div>
        <div style={{ margin: "10px" }}>
          분석 결과
          <div>{resultMent}</div>
        </div>
      </Container>
      <Link href={"/"}><MoveButton value="초기 화면으로" width="auto" margin='10px' /></Link>
    </div>
  )
}
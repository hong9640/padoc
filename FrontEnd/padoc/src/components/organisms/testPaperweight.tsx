'use client';

import { useTestStore } from '@/store/testStore';
import Container from "@/components/atoms/container";
import Text from "@/components/atoms/text";
import { useAutoSizing } from "@/hooks/useAutoSizing";
import MoveButton from "../atoms/moveButton";
import RadioButton from "../atoms/radioButton";
import Link from "next/link";

export default function TestPaperweight() {
  const width = useAutoSizing();
  const { answers, setAnswer } = useTestStore();

  const handleRadioChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setAnswer(name, value);
  };

  const yesCount = Object.values(answers).filter(answer => answer === 'yes').length;

  return (
    <main>
      <Container backgroundColor="beige" borderRadius="30px" width={width} padding="20px">
        <Text fontSize="24px" textAlign="center">
          자가 문진
        </Text>
        <div style={{ fontSize: "16px", lineHeight: "1.6", textAlign: "initial" }}>
          <p>아래의 질문에 답해주세요.</p>
          <div style={{ paddingLeft: "20px" }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>1. 입술, 턱, 손, 팔 또는 다리가 가만히 있을 때 떨립니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q1_yes" name="q1" label="예" value="yes" onChange={handleRadioChange} checked={answers.q1 === 'yes'} />
                <RadioButton id="q1_no" name="q1" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q1 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>2. 걸을 때 발을 끌거나 걸음의 폭이 좁아졌습니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q2_yes" name="q2" label="예" value="yes" onChange={handleRadioChange} checked={answers.q2 === 'yes'} />
                <RadioButton id="q2_no" name="q2" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q2 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>3. 평소 일상 활동에서 움직임이 느려졌습니까? <br />(예: 머리 빗기, 양말 신기, 목욕, 식사 등)</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q3_yes" name="q3" label="예" value="yes" onChange={handleRadioChange} checked={answers.q3 === 'yes'} />
                <RadioButton id="q3_no" name="q3" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q3 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>4. 스스로 혹은 다른 사람들이 보기에 걸을 때 팔을 잘 흔들지 않습니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q4_yes" name="q4" label="예" value="yes" onChange={handleRadioChange} checked={answers.q4 === 'yes'} />
                <RadioButton id="q4_no" name="q4" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q4 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>5. 목소리가 작아졌습니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q5_yes" name="q5" label="예" value="yes" onChange={handleRadioChange} checked={answers.q5 === 'yes'} />
                <RadioButton id="q5_no" name="q5" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q5 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>6. 얼굴이 무표정 해졌습니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q6_yes" name="q6" label="예" value="yes" onChange={handleRadioChange} checked={answers.q6 === 'yes'} />
                <RadioButton id="q6_no" name="q6" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q6 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>7. 전보다 냄새를 잘 못 맡습니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q7_yes" name="q7" label="예" value="yes" onChange={handleRadioChange} checked={answers.q7 === 'yes'} />
                <RadioButton id="q7_no" name="q7" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q7 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>8. 꿈을 꿀 때 말하거나 소리를 지르거나 욕하거나 크게 웃는 일이 발생합니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q8_yes" name="q8" label="예" value="yes" onChange={handleRadioChange} checked={answers.q8 === 'yes'} />
                <RadioButton id="q8_no" name="q8" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q8 === 'no'} />
              </div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: "10px" }}>
              <span>9. 걷기 시작하거나 방향을 바꿀 때 발이 바닥에 붙은 것 같이 잘 안떨어진 적이 있습니까?</span>
              <div style={{ display: 'flex' }}>
                <RadioButton id="q9_yes" name="q9" label="예" value="yes" onChange={handleRadioChange} checked={answers.q9 === 'yes'} />
                <RadioButton id="q9_no" name="q9" label="아니오" value="no" onChange={handleRadioChange} checked={answers.q9 === 'no'} />
              </div>
            </div>
          </div>
        </div>
      </Container>
      <div style={{ textAlign: "center", marginTop: "20px" }}>
        <p>"예"라고 답한 문항 수: {yesCount}</p>
        <Link href={"/"}><MoveButton value="초기 화면으로" width="auto" margin='10px' /></Link>
        <Link href={"/test/ahTest"}><MoveButton value="다음 테스트로" width="auto" margin='10px' /></Link>
      </div>
    </main>
  )
}
'use client';

import Link from "next/link";
import Container from "../atoms/container";
import { useAutoSizing } from "@/hooks/useAutoSizing";
import MoveButton from "../atoms/moveButton";
import Text from "../atoms/text";

export default function TestGuideList() {
  const width = useAutoSizing();

  return (
    <Container backgroundColor="beige" width="100%" borderRadius="30px" padding="20px">
      <p style={{ textAlign: "center", fontWeight: "bold", fontSize: "1.5rem" }}>테스트 전 안내사항</p>
      <div style={{ fontSize: "16px", lineHeight: "1.6", textAlign: "initial" }}>
        <ol style={{ listStyleType: "decimal", paddingLeft: "20px" }}>
          <div>
            <li>
              테스트는 다음과 같은 과정으로 진행됩니다.
              <ol type="a" style={{ listStyleType: "lower-alpha", paddingLeft: "20px", display: "flex", flexDirection: "row", gap: "10px" }}>
                <Container backgroundColor="white" width="100%" borderRadius="10px" padding="10px">
                  <Text textAlign="center">자가 문진</Text>
                </Container>
                <Container backgroundColor="white" width="100%" borderRadius="10px" padding="10px">
                  <Text textAlign="center">모음 5초간 발성</Text>
                </Container>
                <Container backgroundColor="white" width="100%" borderRadius="10px" padding="10px">
                  <Text textAlign="center">정해진 문장 발성</Text>
                </Container>
              </ol>
            </li>
          </div>
          <li style={{ marginTop: "10px" }}>
            본 테스트는 전문 의료 행위가 아닙니다. <br />
            자세한 상담은 전문적인 의사와 진행하시기 바랍니다.
          </li>
        </ol>
      </div>
      <Link
        href="/test/paperweight"
        style={{ display: 'block', width: 'max-content', margin: '16px auto 0', textAlign: 'center' }}
      >
        <MoveButton value="테스트 진행하기" width="150px" />
      </Link>
    </Container>
  );
}

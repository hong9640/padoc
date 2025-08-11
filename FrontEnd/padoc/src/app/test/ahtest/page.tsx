'use client'

import Link from "next/link"
import MoveButton from "@/components/atoms/moveButton"
import TestRecord from "@/components/molecules/testRecord"
import Text from "@/components/atoms/text"
import Container from "@/components/atoms/container"
import FileUpload from "@/components/atoms/fileUpload"

import styles from './ahTest.module.css';

export default function Page() {
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL + "/screening";

  return (
    <main className={styles.page}>
      <div className={styles.surface}>
        {/* 헤더 */}
        <header className={styles.headerBar}>
          <div className={styles.title}><Text>1번 음성 테스트</Text></div>
          <p className={styles.subtitle}>5초간 “아” 소리를 일정하게 내주세요.</p>
        </header>

        {/* 녹음 카드 */}
        <section className={styles.contentCard} aria-labelledby="record-title">
          <h2 id="record-title" className={styles.sectionTitle}>녹음하기</h2>
          <div className={styles.cardBody}>
            <TestRecord testtype="voice_ah" />
          </div>
        </section>

        {/* 업로드 카드 (보조) */}
        <section className={styles.contentCard} aria-labelledby="upload-title">
          <h2 id="upload-title" className={styles.sectionTitle}>또는 파일 업로드</h2>
          <div className={styles.cardBody}>
            {/* 기존 Container는 시각적 일관성을 위해 투명 배경 권장 */}
            <Container backgroundColor="transparent" borderRadius="16px" width="100%" padding="0">
              <div className={styles.uploadBlock}>
                <Text>이미 녹음된 파일이 있다면 업로드하세요.</Text>
                <FileUpload apiUrl={beApiUrl} recording_type="voice_ah" />
              </div>
            </Container>
          </div>
        </section>

        {/* 하단 액션 */}
        <div className={styles.actions}>
          <Link href="/">
            <MoveButton
              value="초기 화면으로"
              width="18rem"
              height="3.5rem"
              fontSize="1.1rem"
              backgroundColor="#1976D2"
              color="#FFFFFF"
              borderRadius="0.75rem"
              margin="0"
            />
          </Link>
        </div>
      </div>
    </main>
  );
}
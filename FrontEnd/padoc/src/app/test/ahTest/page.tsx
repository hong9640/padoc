'use client'

import Link from "next/link"
import MoveButton from "@/components/atoms/moveButton"
import TestRecord from "@/components/molecules/testRecord"
import Text from "@/components/atoms/text"
import Container from "@/components/atoms/container"
import FileUpload from "@/components/atoms/fileUpload"
import LogoutButton from "@/components/atoms/logout"

import styles from './ahTest.module.css';

export default function Page() {
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL + "/screening";

  return (
    <main className={styles.page}>
      <div className={styles.globalLogout}>
        <LogoutButton />
      </div>

      <header className={styles.headerBar}>
        <h1 className={styles.title}>1번 음성 테스트</h1>
        <p className={styles.subtitle}>
          녹음 버튼을 누른 뒤, 가능한 한 길게 안정적으로 "아—"를 발성해주세요.
        </p>
      </header>

      <section className={styles.grid}>
        {/* ✅ sentenceTest와 동일한 '녹음하기' 카드 레이아웃 */}
        <section
          className={`${styles.contentCard} ${styles.leftCol}`}
          aria-labelledby="record-title"
        >
          <h2 id="record-title" className={styles.sectionTitle}>녹음하기</h2>
          <div className={styles.cardBody}>
            {/* ✅ 파형 넘침 방지용 래퍼 */}
            <div className={styles.waveClamp}>
              <TestRecord testtype="voice_ah" />
            </div>
          </div>
        </section>

        <aside className={styles.rightCol}>
          <div className={styles.sideCard}>
            <h3 className={styles.sideTitle}>파일로 제출하기</h3>
            <p className={styles.sideHelp}>녹음이 어렵다면, 저장된 음성 파일을 업로드하세요.</p>
            <div className={styles.uploadBox}>
              <FileUpload apiUrl={beApiUrl} recording_type="voice_ah" />
            </div>
            <div className={styles.tip}>
              • 권장 형식: WAV/MP3<br />
              • 길이: 3–10초
            </div>
          </div>

          <div className={styles.navBox}>
            <Link href={'/'}>
              <MoveButton 
                value="홈으로 돌아가기" 
                width="15rem"
                height="4rem"
                fontSize="1.5rem"
                backgroundColor="var(--accent)"
                color="var(--white)"
                borderRadius="0.75rem"
                margin="0"
              />
            </Link>
          </div>
        </aside>
      </section>
    </main>
  );
}
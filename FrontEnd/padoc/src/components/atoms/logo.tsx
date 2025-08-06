import Link from "next/link"

export default function Logo() {
  return (
    <main style={{ backgroundColor:"white", height:"60px", width:"120px", border:"solid black 1px", borderRadius:"10px", position:"relative" }}>
      <Link href={"/"}>
        <img src="/img/padoc.png" alt="logo image" style={{ height:"100%", display:"block", margin:"auto" }} />
      </Link>
    </main>
  )
}

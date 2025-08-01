export default function FileUpload() {
  return (
    <div>
      <label htmlFor="file">
        <div style={{ height:"auto", width:"100%", backgroundColor:"white", color:"black" }}>파일 업로드 하기</div>
      </label>
      <input type="file" accept=".wav" id="file" name="file" style={{ display:"none" }} />
      {/* <input type="file" accept=".wav" id="file" name="file" /> */}
    </div>
  )
}
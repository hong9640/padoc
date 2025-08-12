interface CheckSendingProps{
  sendingStatus:string;
}

export default function CheckSending({
  sendingStatus
}:CheckSendingProps) {
  let message:string = "UNKNOWN"
  let color:string = "black"
  if (sendingStatus === "sending") {
    message = "sending something..."
    color = "blue"
  } else if (sendingStatus === "done") {
    message = "sended something!"
    color = "green"
  }
  return (
    <div style={{ color }}>
      {message}
    </div>
  )
}
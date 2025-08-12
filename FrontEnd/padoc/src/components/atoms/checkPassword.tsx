interface CheckPasswordProps{
  isMatched?:boolean;
}

export default function CheckPassword({
  isMatched,
}:CheckPasswordProps) {
  let color:string = "var(--text)";
  let text:string = "UNKNOWN";
  if (isMatched === true) {
    color = "var(--success)"
    text = "Password is Matched"
  } else if (isMatched === false) {
    color = "var(--danger)"
    text = "Password is NOT Matched"
  }
  return (
    <p style={{ color }}>{ text }</p>
  )
}

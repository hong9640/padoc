interface CheckPasswordProps{
  isMatched?:boolean;
}

export default function CheckPassword({
  isMatched,
}:CheckPasswordProps) {
  let color:string = "black";
  let text:string = "UNKNOWN";
  if (isMatched === true) {
    color = "green"
    text = "Password is Matched"
  } else if (isMatched === false) {
    color = "red"
    text = "Password is NOT Matched"
  }
  return (
    <p style={{ color }}>{ text }</p>
  )
}

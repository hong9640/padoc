interface PasswordInputFormProps {
  id?: string;
  height?: string;
  width?: string;
  color?: string;
  textAlign?: React.CSSProperties['textAlign'];
  fontSize?: string;
  fontFamily?: string;
  fontStyle?: React.CSSProperties['fontStyle'];
  placeholder?: string;
}

export default function PasswordInputForm({
  id,
  height = 'auto',
  width = '100%',
  color = 'black',
  textAlign = 'start',
  fontSize = '1rem',
  fontFamily = 'Arial',
  fontStyle = 'normal',
  placeholder = '입력해주세요'
}: PasswordInputFormProps) {
  return (
    <input
      type="password"
      id={id}
      placeholder={placeholder}
      style={{
        display: 'inline-block',
        height,
        width,
        color,
        textAlign,
        fontSize,
        fontFamily,
        fontStyle,
        backgroundColor: 'white',
        border: '1px solid #ccc',
        borderRadius: '4px',
        padding: '4px 8px'
      }}
    />
  );
}

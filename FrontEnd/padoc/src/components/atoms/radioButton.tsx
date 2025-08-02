'use client';

interface RadioButtonProps {
  id: string;
  name: string;
  label: string;
  height?: string;
  width?: string;
  selectedColor?: string;
  borderColor?: string;
  labelColor?: string;
  defaultChecked?: boolean;
}

export default function RadioButton({
  id,
  name,
  label,
  height = '40px',
  width = '80px',
  selectedColor = '#113172',
  borderColor = '#ccc',
  labelColor = '#000',
  defaultChecked = false,
}: RadioButtonProps) {
  return (
    <label htmlFor={id} style={{ cursor: 'pointer', display: 'inline-block' }}>
      <input
        type="radio"
        id={id}
        name={name}
        defaultChecked={defaultChecked}
        style={{
          display: 'none',
        }}
      />
      <div
        className="radio-box"
        style={{
          height,
          width,
          lineHeight: height,
          textAlign: 'center',
          border: `2px solid ${borderColor}`,
          color: labelColor,
          userSelect: 'none',
          borderRadius: '6px',
          transition: 'all 0.2s',
        }}
      >
        {label}
      </div>

      <style jsx>{`
        input[type="radio"]:checked + .radio-box {
          background-color: ${selectedColor};
          color: white;
          border-color: ${selectedColor};
        }

        input[type="radio"]:hover + .radio-box {
          opacity: 0.85;
        }
      `}</style>
    </label>
  );
}

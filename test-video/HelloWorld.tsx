import { AbsoluteFill, interpolate, useCurrentFrame, Text } from 'remotion';

export const HelloWorld = () => {
  const frame = useCurrentFrame();
  
  const opacity = interpolate(frame, [0, 30], [0, 1]);
  
  return (
    <AbsoluteFill style={{ backgroundColor: '#1a1a2e' }}>
      <Text style={{ 
        color: 'white', 
        fontSize: 60,
        textAlign: 'center',
        marginTop: '40%',
        opacity 
      }}>
        ¡Hola desde Remotion! 🎬
      </Text>
    </AbsoluteFill>
  );
};

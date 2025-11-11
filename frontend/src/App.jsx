import React, { useState } from 'react';
import axios from 'axios';

function App(){
  const [features, setFeatures] = useState({
    speed_kmph: 80,
    temperature_c: 25,
    elevation_gain_m: 0,
    payload_kg: 75,
    battery_health_pct: 95,
    hvac_on: 0
  });
  const [prediction, setPrediction] = useState(null);
  const [chatPrompt, setChatPrompt] = useState('');
  const [chatResponse, setChatResponse] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFeatures(prev => ({...prev, [name]: Number(value)}));
  };

  const submitPredict = async () => {
    try{
      const res = await axios.post('http://localhost:5000/predict', {features});
      if(res.data.success) setPrediction(res.data.predicted_range_km.toFixed(2));
      else alert('Prediction failed: ' + res.data.error);
    }catch(err){
      alert('Error: ' + err.message);
    }
  };

  const submitChat = async () => {
    try{
      const prompt = chatPrompt || `Estimate range for features: ${JSON.stringify(features)}`;
      const res = await axios.post('http://localhost:5000/chat', {prompt});
      if(res.data.success) setChatResponse(res.data.response);
      else alert('Chat failed: ' + res.data.error);
    }catch(err){
      alert('Error: ' + err.message);
    }
  };

  return (
    <div style={{fontFamily:'Arial, sans-serif', padding:20, maxWidth:800, margin:'auto'}}>
      <h1>EV Range Forecasting Assistant</h1>

      <section style={{border:'1px solid #ddd', padding:15, borderRadius:8, marginBottom:20}}>
        <h2>Predict Range</h2>
        <div style={{display:'grid', gridTemplateColumns:'1fr 1fr', gap:10}}>
          {Object.keys(features).map(k => (
            <label key={k} style={{display:'block'}}>
              <div style={{fontSize:12, color:'#555'}}>{k}</div>
              <input name={k} value={features[k]} onChange={handleChange} style={{width:'100%'}} />
            </label>
          ))}
        </div>
        <button onClick={submitPredict} style={{marginTop:10}}>Predict</button>
        {prediction && <div style={{marginTop:10}}>Predicted range: <strong>{prediction} km</strong></div>}
      </section>

      <section style={{border:'1px solid #ddd', padding:15, borderRadius:8}}>
        <h2>Chat with the Assistant</h2>
        <textarea rows={3} style={{width:'100%'}} value={chatPrompt} onChange={e=>setChatPrompt(e.target.value)} placeholder="Ask about the prediction or how to improve range..." />
        <button onClick={submitChat} style={{marginTop:10}}>Send to Chatbot</button>
        {chatResponse && <div style={{whiteSpace:'pre-wrap', marginTop:10, background:'#f7f7f7', padding:10, borderRadius:6}}>{chatResponse}</div>}
      </section>
    </div>
  );
}

export default App;

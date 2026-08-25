import { useState } from 'react';
import axios from 'axios';
import './App.css';

// Using relative path so Vite proxy handles CORS and routes to n8n automatically
// Change to '/webhook/chat' if the workflow is ACTIVATED in n8n.
// Change to '/webhook-test/chat' if you are clicking "Test Workflow" in n8n.
const N8N_WEBHOOK_URL = '/webhook-test/chat'; 

function App() {
  const [chatId, setChatId] = useState('user123');
  const [file, setFile] = useState(null);
  
  // States
  const [summary, setSummary] = useState('');
  const [questions, setQuestions] = useState('');
  const [userAnswer, setUserAnswer] = useState('');
  const [validationResult, setValidationResult] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = (e) => setFile(e.target.files[0]);

  // Upload file sends it to n8n
  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first.');
      return;
    }
    setLoading(true);
    setError('');
    setSummary('');
    setQuestions('');
    
    const formData = new FormData();
    formData.append('file', file); // changed to 'file' to match python backend directly
    formData.append('chat_id', chatId);

    try {
      // Send to n8n
      const res = await axios.post(N8N_WEBHOOK_URL, formData);
      
      // n8n returns the generated questions and summary
      if (res.data.status === 'success') {
        setSummary(res.data.summary_text);
        setQuestions(res.data.text);
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  // Submit answer sends text to n8n
  const handleValidate = async () => {
    if (!userAnswer) {
      setError('Please enter an answer (e.g. "1. A").');
      return;
    }
    setLoading(true);
    setError('');
    setValidationResult('');

    try {
      // Send JSON text to n8n
      const res = await axios.post(N8N_WEBHOOK_URL, {
        chat_id: chatId,
        text: userAnswer
      });
      
      // n8n returns the feedback directly via Respond to Webhook node
      if (res.data.status === 'success') {
        setValidationResult(res.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <header>
        <h1>NLP Pipeline Evaluator</h1>
        <p>Connected through n8n Webhook</p>
      </header>

      {error && <div className="error">{error}</div>}

      <div className="card">
        <h2>1. Session</h2>
        <div className="input-group">
          <label>Chat ID / Session ID:</label>
          <input 
            type="text" 
            value={chatId} 
            onChange={(e) => setChatId(e.target.value)} 
          />
        </div>
      </div>

      <div className="card">
        <h2>2. Upload Document (Triggers n8n -&gt; BART -&gt; Gemini)</h2>
        <div className="input-group">
          <input type="file" accept=".pdf,.docx,.txt" onChange={handleFileChange} />
          <button onClick={handleUpload} disabled={loading}>
            {loading ? 'Running AI (Takes ~15s)...' : 'Upload & Generate'}
          </button>
        </div>
        
        {summary && (
          <div className="result-box">
            <h3>Summary (from BART)</h3>
            <p>{summary}</p>
          </div>
        )}
        
        {questions && (
          <div className="result-box success">
            <h3>Questions Generated (from Gemini)</h3>
            <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit' }}>{questions}</pre>
          </div>
        )}
      </div>

      <div className="card">
        <h2>3. Evaluate Answer (Triggers n8n -&gt; DeBERTa -&gt; Gemini)</h2>
        <div className="input-group">
          <input 
            type="text" 
            placeholder="User Answer (e.g. '1. A')" 
            value={userAnswer}
            onChange={(e) => setUserAnswer(e.target.value)}
          />
          <button onClick={handleValidate} disabled={loading}>
            {loading ? 'Validating...' : 'Validate Answer'}
          </button>
        </div>
        
        {validationResult && (
          <div className={`result-box ${validationResult.type === 'correct' ? 'success' : 'fail'}`}>
            <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit', margin: 0 }}>
              {validationResult.message}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;

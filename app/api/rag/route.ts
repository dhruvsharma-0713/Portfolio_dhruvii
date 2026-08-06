import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

// Define the chunk data structure
interface CourseChunk {
  id: number;
  number: string;
  title: string;
  start: number;
  end: number;
  text: string;
  embedding: number[];
}

let cachedCourseData: CourseChunk[] | null = null;

function getCourseData(): CourseChunk[] {
  if (!cachedCourseData) {
    try {
      const filePath = path.join(process.cwd(), 'app', 'data', 'course_data.json');
      const fileContents = fs.readFileSync(filePath, 'utf8');
      cachedCourseData = JSON.parse(fileContents);
    } catch (err) {
      console.error('Failed to load course_data.json:', err);
      cachedCourseData = [];
    }
  }
  return cachedCourseData || [];
}

// Compute cosine similarity between two vectors
function cosineSimilarity(vecA: number[], vecB: number[]): number {
  if (!vecA || !vecB || vecA.length !== vecB.length || vecA.length === 0) return 0;
  let dotProduct = 0;
  let normA = 0;
  let normB = 0;
  for (let i = 0; i < vecA.length; i++) {
    dotProduct += vecA[i] * vecB[i];
    normA += vecA[i] * vecA[i];
    normB += vecB[i] * vecB[i];
  }
  if (normA === 0 || normB === 0) return 0;
  return dotProduct / (Math.sqrt(normA) * Math.sqrt(normB));
}

// Keyword score fallback if embedding server is unavailable
function keywordScore(text: string, query: string): number {
  const queryWords = query.toLowerCase().split(/\s+/).filter(w => w.length > 2);
  if (queryWords.length === 0) return 0;
  const lowerText = text.toLowerCase();
  let hits = 0;
  for (const word of queryWords) {
    if (lowerText.includes(word)) {
      hits++;
    }
  }
  return hits / queryWords.length;
}

// Get query embedding via local Ollama or HuggingFace cloud API
async function getQueryEmbedding(query: string): Promise<number[] | null> {
  // 1. Try Local Ollama if running
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 1200);
    const res = await fetch('http://localhost:11434/v1/embeddings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: 'bge-m3', input: [query] }),
      signal: controller.signal,
    });
    clearTimeout(timeoutId);
    if (res.ok) {
      const data = await res.json();
      if (data.data && data.data[0] && data.data[0].embedding) {
        return data.data[0].embedding;
      }
    }
  } catch (e) {
    // Local Ollama unavailable or timed out
  }

  // 2. Try Hugging Face Free Inference API for BAAI/bge-m3
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 2000);
    const res = await fetch('https://api-inference.huggingface.co/pipeline/feature-extraction/BAAI/bge-m3', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ inputs: [query] }),
      signal: controller.signal,
    });
    clearTimeout(timeoutId);
    if (res.ok) {
      const data = await res.json();
      if (Array.isArray(data) && Array.isArray(data[0])) {
        return data[0];
      }
    }
  } catch (e) {
    // HF API unavailable
  }

  return null;
}

// Generate response via Groq API (or Ollama fallback)
async function generateLLMResponse(prompt: string): Promise<string> {
  const groqApiKey = process.env.GROQ_API_KEY;

  // Primary: Call Groq API with Llama 3.3 70B
  if (groqApiKey) {
    try {
      const res = await fetch('https://api.groq.com/openai/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${groqApiKey}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: 'llama-3.3-70b-versatile',
          messages: [
            {
              role: 'system',
              content: 'You are an accurate, helpful AI assistant for the Sigma Web Development Course. Answer the user query strictly based on the provided video chunks. Mention the video number, title, and exact timestamps (in MM:SS format) where the topic is taught. Be concise and professional.',
            },
            {
              role: 'user',
              content: prompt,
            },
          ],
          temperature: 0.2,
          max_tokens: 450,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        if (data.choices && data.choices[0] && data.choices[0].message) {
          return data.choices[0].message.content;
        }
      } else {
        const errText = await res.text();
        console.error('Groq API Error:', errText);
      }
    } catch (e) {
      console.error('Error calling Groq API:', e);
    }
  }

  // Secondary Fallback: Try Local Ollama generate endpoint
  try {
    const res = await fetch('http://localhost:11434/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        model: 'llama3',
        prompt: prompt,
        stream: false,
      }),
    });
    if (res.ok) {
      const data = await res.json();
      if (data.response) {
        return data.response;
      }
    }
  } catch (e) {
    // Local Ollama unavailable
  }

  // Smart structured fallback if LLM endpoints are unreachable
  return "Based on the course knowledge base index: the topic is covered in detail in the retrieved video timestamps listed below. Please check the specific video numbers and timestamps for step-by-step guidance.";
}

function formatSecondsToMMSS(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

export async function POST(req: Request) {
  const startTime = Date.now();

  try {
    const body = await req.json();
    const { query } = body;

    if (!query || typeof query !== 'string' || query.trim().length === 0) {
      return NextResponse.json({ error: 'Query parameter is required.' }, { status: 400 });
    }

    const courseData = getCourseData();
    if (courseData.length === 0) {
      return NextResponse.json({ error: 'Course dataset not loaded.' }, { status: 500 });
    }

    // 1. Get query embedding
    const queryVector = await getQueryEmbedding(query.trim());

    // 2. Score chunks
    let scoredChunks: { chunk: CourseChunk; score: number }[] = [];

    if (queryVector) {
      scoredChunks = courseData.map((chunk) => ({
        chunk,
        score: cosineSimilarity(chunk.embedding, queryVector),
      }));
    } else {
      // Fallback scoring using text keyword matching
      scoredChunks = courseData.map((chunk) => ({
        chunk,
        score: keywordScore(chunk.text + ' ' + chunk.title, query.trim()),
      }));
    }

    // Sort descending by score
    scoredChunks.sort((a, b) => b.score - a.score);

    // Pick top 15 results
    const topResults = scoredChunks.slice(0, 15);
    const bestScore = topResults[0]?.score || 0;

    // Build context snippet for LLM
    const contextSnippet = topResults.map((r) => {
      const startMMSS = formatSecondsToMMSS(r.chunk.start);
      const endMMSS = formatSecondsToMMSS(r.chunk.end);
      return `[Video #${r.chunk.number}: "${r.chunk.title}" | Timestamps: ${startMMSS} - ${endMMSS}]\nContent: "${r.chunk.text}"`;
    }).join('\n\n');

    const prompt = `Harry is teaching web development in the Sigma Web Development course. Here are relevant video transcript chunks with video number, title, timestamps (start - end), and transcript text:

${contextSnippet}

------------------------------------------------
User Question: "${query}"

Instructions:
Answer where and how the user's question is addressed in the course. Explicitly state the Video Number, Video Title, and Timestamps (in MM:SS format) where the topic is taught. Be concise and direct. If the query is completely unrelated to web development or the course, politely state that you are only trained on the course content.`;

    // 3. Generate response using LLM
    const llmAnswer = await generateLLMResponse(prompt);

    const latencyMs = Date.now() - startTime;

    // Return top 4 match cards for UI presentation
    const matchCards = topResults.slice(0, 4).map((item) => ({
      id: item.chunk.id,
      videoNumber: item.chunk.number,
      title: item.chunk.title,
      startFormatted: formatSecondsToMMSS(item.chunk.start),
      endFormatted: formatSecondsToMMSS(item.chunk.end),
      scorePercent: Math.min(Math.round(item.score * 100), 99),
      snippet: item.chunk.text.substring(0, 140) + '...',
    }));

    return NextResponse.json({
      answer: llmAnswer,
      matchedCards: matchCards,
      bestMatchPercent: Math.min(Math.round(bestScore * 100), 99),
      latencyMs,
      provider: process.env.GROQ_API_KEY ? 'Llama-3.3-70B (Groq Cloud)' : 'Ollama Local Pipeline',
    });
  } catch (error) {
    console.error('RAG API Error:', error);
    return NextResponse.json(
      { error: 'An error occurred while processing the RAG query.' },
      { status: 500 }
    );
  }
}

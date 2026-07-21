import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    
    // Forward the investigation request to the Python FastAPI backend
    const backendUrl = process.env.BACKEND_API_URL || 'http://127.0.0.1:8000';
    const response = await fetch(`${backendUrl}/api/investigate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      const errorText = await response.text();
      return NextResponse.json(
        { error: `Backend error: ${errorText}` },
        { status: response.status }
      );
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch (error: any) {
    console.error('Error in proxy investigate:', error);
    return NextResponse.json(
      { error: `Failed to communicate with Python backend: ${error.message}` },
      { status: 500 }
    );
  }
}

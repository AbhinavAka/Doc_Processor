import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import ChatInterface from '../ChatInterface';
import { chatAPI } from '../../services/api';

// Mock the API
jest.mock('../../services/api');

describe('ChatInterface', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders chat interface', () => {
    render(<ChatInterface />);
    
    expect(screen.getByText('Chat with Documents')).toBeInTheDocument();
    expect(screen.getByText('Ask me anything about your uploaded documents!')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Ask about your documents...')).toBeInTheDocument();
  });

  test('sends message and displays response', async () => {
    const mockResponse = {
      data: {
        message: 'This is a test response',
        session_id: 'test-session-123',
        sources: [],
        context_documents: []
      }
    };
    
    chatAPI.sendMessage.mockResolvedValue(mockResponse);
    
    render(<ChatInterface />);
    
    const input = screen.getByPlaceholderText('Ask about your documents...');
    const sendButton = screen.getByRole('button', { name: /send/i });
    
    fireEvent.change(input, { target: { value: 'What is this document about?' } });
    fireEvent.click(sendButton);
    
    // Check user message appears
    expect(screen.getByText('What is this document about?')).toBeInTheDocument();
    
    await waitFor(() => {
      expect(chatAPI.sendMessage).toHaveBeenCalledWith('What is this document about?', null);
      expect(screen.getByText('This is a test response')).toBeInTheDocument();
    });
  });

  test('shows loading state while sending message', async () => {
    chatAPI.sendMessage.mockImplementation(() => 
      new Promise(resolve => setTimeout(resolve, 100))
    );
    
    render(<ChatInterface />);
    
    const input = screen.getByPlaceholderText('Ask about your documents...');
    const sendButton = screen.getByRole('button', { name: /send/i });
    
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.click(sendButton);
    
    expect(screen.getByText('Thinking...')).toBeInTheDocument();
  });

  test('handles API error gracefully', async () => {
    chatAPI.sendMessage.mockRejectedValue(new Error('API Error'));
    
    render(<ChatInterface />);
    
    const input = screen.getByPlaceholderText('Ask about your documents...');
    const sendButton = screen.getByRole('button', { name: /send/i });
    
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.click(sendButton);
    
    await waitFor(() => {
      expect(screen.getByText(/encountered an error/i)).toBeInTheDocument();
    });
  });

  test('clears chat when clear button is clicked', async () => {
    const mockResponse = {
      data: {
        message: 'Test response',
        session_id: 'test-session-123',
        sources: [],
        context_documents: []
      }
    };
    
    chatAPI.sendMessage.mockResolvedValue(mockResponse);
    
    render(<ChatInterface />);
    
    // Send a message first
    const input = screen.getByPlaceholderText('Ask about your documents...');
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.click(screen.getByRole('button', { name: /send/i }));
    
    await waitFor(() => {
      expect(screen.getByText('Test response')).toBeInTheDocument();
    });
    
    // Clear chat
    const clearButton = screen.getByText('Clear Chat');
    fireEvent.click(clearButton);
    
    expect(screen.queryByText('Test response')).not.toBeInTheDocument();
    expect(screen.getByText('Ask me anything about your uploaded documents!')).toBeInTheDocument();
  });

  test('disables send button when input is empty', () => {
    render(<ChatInterface />);
    
    const sendButton = screen.getByRole('button', { name: /send/i });
    expect(sendButton).toBeDisabled();
    
    const input = screen.getByPlaceholderText('Ask about your documents...');
    fireEvent.change(input, { target: { value: 'Test message' } });
    
    expect(sendButton).not.toBeDisabled();
  });
});

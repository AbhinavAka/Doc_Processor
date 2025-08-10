import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import DocumentUpload from '../DocumentUpload';
import { documentAPI } from '../../services/api';

// Mock the API
jest.mock('../../services/api');

describe('DocumentUpload', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders upload component', () => {
    render(<DocumentUpload />);
    
    expect(screen.getByText('Upload Document')).toBeInTheDocument();
    expect(screen.getByText('Drag & drop a document here')).toBeInTheDocument();
    expect(screen.getByText('or click to select a file')).toBeInTheDocument();
  });

  test('shows drag active state', () => {
    render(<DocumentUpload />);
    
    const dropzone = screen.getByText('Drag & drop a document here').closest('div');
    
    // Simulate drag enter
    fireEvent.dragEnter(dropzone);
    
    expect(screen.getByText('Drop the file here')).toBeInTheDocument();
  });

  test('handles successful file upload', async () => {
    const mockResponse = {
      data: {
        id: 1,
        filename: 'test.pdf',
        status: 'pending'
      }
    };
    
    documentAPI.upload.mockResolvedValue(mockResponse);
    
    const onUploadSuccess = jest.fn();
    render(<DocumentUpload onUploadSuccess={onUploadSuccess} />);
    
    const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('textbox', { hidden: true });
    
    fireEvent.change(input, { target: { files: [file] } });
    
    await waitFor(() => {
      expect(documentAPI.upload).toHaveBeenCalledWith(file);
      expect(onUploadSuccess).toHaveBeenCalledWith(mockResponse.data);
      expect(screen.getByText(/uploaded successfully/i)).toBeInTheDocument();
    });
  });

  test('handles upload error', async () => {
    const mockError = {
      response: {
        data: {
          detail: 'File too large'
        }
      }
    };
    
    documentAPI.upload.mockRejectedValue(mockError);
    
    render(<DocumentUpload />);
    
    const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('textbox', { hidden: true });
    
    fireEvent.change(input, { target: { files: [file] } });
    
    await waitFor(() => {
      expect(screen.getByText('File too large')).toBeInTheDocument();
    });
  });

  test('shows uploading state', async () => {
    // Mock a delayed response
    documentAPI.upload.mockImplementation(() => 
      new Promise(resolve => setTimeout(resolve, 100))
    );
    
    render(<DocumentUpload />);
    
    const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('textbox', { hidden: true });
    
    fireEvent.change(input, { target: { files: [file] } });
    
    expect(screen.getByText('Uploading...')).toBeInTheDocument();
  });
});

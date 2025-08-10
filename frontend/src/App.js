import React, { useState } from 'react';
import { FileText, MessageSquare, Upload, BarChart3 } from 'lucide-react';
import DocumentUpload from './components/DocumentUpload';
import DocumentList from './components/DocumentList';
import ChatInterface from './components/ChatInterface';

function App() {
  const [activeTab, setActiveTab] = useState('upload');
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleUploadSuccess = () => {
    setRefreshTrigger(prev => prev + 1);
    setActiveTab('documents');
  };

  const tabs = [
    { id: 'upload', label: 'Upload', icon: Upload },
    { id: 'documents', label: 'Documents', icon: FileText },
    { id: 'chat', label: 'Chat', icon: MessageSquare },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-3">
              <div className="bg-primary-600 p-2 rounded-lg">
                <BarChart3 className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  VBC Document Processor
                </h1>
                <p className="text-sm text-gray-600">
                  AI-powered document analysis for value-based contracts
                </p>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors duration-200 ${
                    activeTab === tab.id
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Primary Content Area */}
          <div className="lg:col-span-2">
            {activeTab === 'upload' && (
              <DocumentUpload onUploadSuccess={handleUploadSuccess} />
            )}
            
            {activeTab === 'documents' && (
              <DocumentList refreshTrigger={refreshTrigger} />
            )}
            
            {activeTab === 'chat' && (
              <div className="h-[600px]">
                <ChatInterface />
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Quick Stats */}
            <div className="card">
              <h3 className="text-lg font-semibold mb-4">Quick Stats</h3>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Total Documents</span>
                  <span className="font-medium">-</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Processed</span>
                  <span className="font-medium text-green-600">-</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Processing</span>
                  <span className="font-medium text-blue-600">-</span>
                </div>
              </div>
            </div>

            {/* Features */}
            <div className="card">
              <h3 className="text-lg font-semibold mb-4">Features</h3>
              <div className="space-y-3">
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-primary-500 rounded-full mt-2"></div>
                  <div>
                    <p className="font-medium text-gray-900">Smart Classification</p>
                    <p className="text-sm text-gray-600">Automatically classify contracts, reports, and invoices</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-primary-500 rounded-full mt-2"></div>
                  <div>
                    <p className="font-medium text-gray-900">Data Extraction</p>
                    <p className="text-sm text-gray-600">Extract key information and structured data</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-primary-500 rounded-full mt-2"></div>
                  <div>
                    <p className="font-medium text-gray-900">Semantic Search</p>
                    <p className="text-sm text-gray-600">Find relevant information using natural language</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-primary-500 rounded-full mt-2"></div>
                  <div>
                    <p className="font-medium text-gray-900">AI Chat</p>
                    <p className="text-sm text-gray-600">Ask questions about your documents</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Help */}
            <div className="card">
              <h3 className="text-lg font-semibold mb-4">Getting Started</h3>
              <div className="space-y-2 text-sm text-gray-600">
                <p>1. Upload your PDF documents using the Upload tab</p>
                <p>2. Wait for processing to complete</p>
                <p>3. View processed documents in the Documents tab</p>
                <p>4. Use the Chat tab to ask questions about your documents</p>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;

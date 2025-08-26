import React, { useState, useCallback } from 'react';
import { Upload, Download, FileText, AlertCircle, CheckCircle, Loader2 } from 'lucide-react';

interface FileProcessorState {
  originalContent: string;
  modifiedContent: string;
  fileName: string;
  processing: boolean;
  error: string | null;
  success: string | null;
}

type ModificationType = 'uppercase' | 'lowercase' | 'reverse' | 'wordcount' | 'removeSpaces' | 'addLineNumbers';

function App() {
  const [state, setState] = useState<FileProcessorState>({
    originalContent: '',
    modifiedContent: '',
    fileName: '',
    processing: false,
    error: null,
    success: null,
  });

  const [modificationType, setModificationType] = useState<ModificationType>('uppercase');

  const clearMessages = useCallback(() => {
    setState(prev => ({ ...prev, error: null, success: null }));
  }, []);

  const handleFileRead = useCallback((file: File) => {
    setState(prev => ({ ...prev, processing: true, error: null, success: null }));

    // Simulate file reading with potential errors
    const reader = new FileReader();
    
    reader.onload = (e) => {
      try {
        const content = e.target?.result as string;
        
        if (!content) {
          setState(prev => ({
            ...prev,
            processing: false,
            error: 'File appears to be empty or could not be read.'
          }));
          return;
        }

        if (content.length > 1000000) { // 1MB limit
          setState(prev => ({
            ...prev,
            processing: false,
            error: 'File is too large. Please select a file smaller than 1MB.'
          }));
          return;
        }

        setState(prev => ({
          ...prev,
          originalContent: content,
          fileName: file.name,
          processing: false,
          success: `Successfully loaded "${file.name}" (${content.length} characters)`
        }));
      } catch (err) {
        setState(prev => ({
          ...prev,
          processing: false,
          error: `Error reading file: ${err instanceof Error ? err.message : 'Unknown error'}`
        }));
      }
    };

    reader.onerror = () => {
      setState(prev => ({
        ...prev,
        processing: false,
        error: 'Failed to read the file. The file might be corrupted or in an unsupported format.'
      }));
    };

    reader.onabort = () => {
      setState(prev => ({
        ...prev,
        processing: false,
        error: 'File reading was cancelled.'
      }));
    };

    try {
      reader.readAsText(file);
    } catch (err) {
      setState(prev => ({
        ...prev,
        processing: false,
        error: `Cannot read file: ${err instanceof Error ? err.message : 'Unknown error'}`
      }));
    }
  }, []);

  const handleFileUpload = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    
    if (!file) {
      setState(prev => ({ ...prev, error: 'No file selected.' }));
      return;
    }

    // Validate file type
    const allowedTypes = ['text/plain', 'text/csv', 'application/json', 'text/html', 'text/css', 'text/javascript'];
    const isTextFile = allowedTypes.includes(file.type) || file.name.match(/\.(txt|md|json|html|css|js|ts|jsx|tsx|py|java|cpp|c|php|rb|go|rs)$/);
    
    if (!isTextFile) {
      setState(prev => ({
        ...prev,
        error: 'Please select a text file. Supported formats: .txt, .md, .json, .html, .css, .js, etc.'
      }));
      return;
    }

    handleFileRead(file);
  }, [handleFileRead]);

  const modifyContent = useCallback((content: string, type: ModificationType): string => {
    switch (type) {
      case 'uppercase':
        return content.toUpperCase();
      case 'lowercase':
        return content.toLowerCase();
      case 'reverse':
        return content.split('').reverse().join('');
      case 'wordcount':
        const words = content.trim().split(/\s+/).filter(word => word.length > 0);
        const lines = content.split('\n').length;
        const chars = content.length;
        return `=== FILE STATISTICS ===\n` +
               `Original filename: ${state.fileName}\n` +
               `Total characters: ${chars}\n` +
               `Total words: ${words.length}\n` +
               `Total lines: ${lines}\n` +
               `Average words per line: ${(words.length / lines).toFixed(2)}\n\n` +
               `=== ORIGINAL CONTENT ===\n${content}`;
      case 'removeSpaces':
        return content.replace(/\s+/g, ' ').trim();
      case 'addLineNumbers':
        return content.split('\n').map((line, index) => `${(index + 1).toString().padStart(3, '0')}: ${line}`).join('\n');
      default:
        return content;
    }
  }, [state.fileName]);

  const handleProcessFile = useCallback(() => {
    if (!state.originalContent) {
      setState(prev => ({ ...prev, error: 'Please upload a file first.' }));
      return;
    }

    setState(prev => ({ ...prev, processing: true, error: null, success: null }));

    try {
      // Simulate processing delay
      setTimeout(() => {
        try {
          const modified = modifyContent(state.originalContent, modificationType);
          setState(prev => ({
            ...prev,
            modifiedContent: modified,
            processing: false,
            success: `Successfully processed file using "${modificationType}" modification.`
          }));
        } catch (err) {
          setState(prev => ({
            ...prev,
            processing: false,
            error: `Error processing file: ${err instanceof Error ? err.message : 'Unknown error'}`
          }));
        }
      }, 1000);
    } catch (err) {
      setState(prev => ({
        ...prev,
        processing: false,
        error: `Processing failed: ${err instanceof Error ? err.message : 'Unknown error'}`
      }));
    }
  }, [state.originalContent, modificationType, modifyContent]);

  const handleDownload = useCallback(() => {
    if (!state.modifiedContent) {
      setState(prev => ({ ...prev, error: 'No processed content to download.' }));
      return;
    }

    try {
      const blob = new Blob([state.modifiedContent], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      
      const extension = state.fileName.split('.').pop() || 'txt';
      const baseName = state.fileName.replace(/\.[^/.]+$/, '');
      const newFileName = `${baseName}_${modificationType}.${extension}`;
      
      a.href = url;
      a.download = newFileName;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);

      setState(prev => ({
        ...prev,
        success: `Downloaded "${newFileName}" successfully.`
      }));
    } catch (err) {
      setState(prev => ({
        ...prev,
        error: `Download failed: ${err instanceof Error ? err.message : 'Unknown error'}`
      }));
    }
  }, [state.modifiedContent, state.fileName, modificationType]);

  const modificationOptions = [
    { value: 'uppercase', label: 'Convert to Uppercase', description: 'Converts all text to uppercase letters' },
    { value: 'lowercase', label: 'Convert to Lowercase', description: 'Converts all text to lowercase letters' },
    { value: 'reverse', label: 'Reverse Characters', description: 'Reverses the order of all characters' },
    { value: 'wordcount', label: 'Add Statistics', description: 'Adds word count and file statistics' },
    { value: 'removeSpaces', label: 'Normalize Spaces', description: 'Removes extra whitespace and normalizes spaces' },
    { value: 'addLineNumbers', label: 'Add Line Numbers', description: 'Adds line numbers to each line' },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Header */}
          <div className="text-center mb-8">
            <div className="flex justify-center mb-4">
              <div className="p-3 bg-blue-600 rounded-full">
                <FileText className="w-8 h-8 text-white" />
              </div>
            </div>
            <h1 className="text-4xl font-bold text-gray-900 mb-2">
              File Processor Pro
            </h1>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Upload, modify, and download text files with comprehensive error handling and multiple processing options.
            </p>
          </div>

          {/* Error/Success Messages */}
          {(state.error || state.success) && (
            <div className="mb-6">
              {state.error && (
                <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start">
                  <AlertCircle className="w-5 h-5 text-red-500 mt-0.5 mr-3 flex-shrink-0" />
                  <div className="flex-1">
                    <h3 className="text-red-800 font-medium mb-1">Error</h3>
                    <p className="text-red-700 text-sm">{state.error}</p>
                  </div>
                  <button
                    onClick={clearMessages}
                    className="text-red-400 hover:text-red-600 ml-2"
                  >
                    ×
                  </button>
                </div>
              )}
              {state.success && (
                <div className="bg-green-50 border border-green-200 rounded-lg p-4 flex items-start">
                  <CheckCircle className="w-5 h-5 text-green-500 mt-0.5 mr-3 flex-shrink-0" />
                  <div className="flex-1">
                    <h3 className="text-green-800 font-medium mb-1">Success</h3>
                    <p className="text-green-700 text-sm">{state.success}</p>
                  </div>
                  <button
                    onClick={clearMessages}
                    className="text-green-400 hover:text-green-600 ml-2"
                  >
                    ×
                  </button>
                </div>
              )}
            </div>
          )}

          {/* Main Content */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Left Panel - File Upload and Processing */}
            <div className="space-y-6">
              {/* File Upload */}
              <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
                  <Upload className="w-5 h-5 mr-2 text-blue-600" />
                  Upload File
                </h2>
                <div className="space-y-4">
                  <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-blue-400 transition-colors">
                    <input
                      type="file"
                      onChange={handleFileUpload}
                      accept=".txt,.md,.json,.html,.css,.js,.ts,.jsx,.tsx,.py,.java,.cpp,.c,.php,.rb,.go,.rs"
                      className="hidden"
                      id="file-upload"
                      disabled={state.processing}
                    />
                    <label
                      htmlFor="file-upload"
                      className="cursor-pointer flex flex-col items-center"
                    >
                      <Upload className="w-8 h-8 text-gray-400 mb-2" />
                      <span className="text-sm font-medium text-gray-900">
                        Click to upload a text file
                      </span>
                      <span className="text-xs text-gray-500 mt-1">
                        Supports: .txt, .md, .json, .html, .css, .js, .py, etc.
                      </span>
                    </label>
                  </div>
                  
                  {state.fileName && (
                    <div className="bg-blue-50 rounded-lg p-3">
                      <p className="text-sm font-medium text-blue-800">
                        Loaded: {state.fileName}
                      </p>
                      <p className="text-xs text-blue-600">
                        {state.originalContent.length} characters
                      </p>
                    </div>
                  )}
                </div>
              </div>

              {/* Modification Options */}
              <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  Processing Options
                </h2>
                <div className="space-y-3">
                  {modificationOptions.map((option) => (
                    <label
                      key={option.value}
                      className="flex items-start p-3 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                    >
                      <input
                        type="radio"
                        name="modification"
                        value={option.value}
                        checked={modificationType === option.value}
                        onChange={(e) => setModificationType(e.target.value as ModificationType)}
                        className="mt-1 text-blue-600"
                      />
                      <div className="ml-3">
                        <div className="font-medium text-gray-900">{option.label}</div>
                        <div className="text-sm text-gray-500">{option.description}</div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>

              {/* Process Button */}
              <button
                onClick={handleProcessFile}
                disabled={!state.originalContent || state.processing}
                className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-medium py-3 px-4 rounded-lg transition-colors flex items-center justify-center"
              >
                {state.processing ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Processing...
                  </>
                ) : (
                  'Process File'
                )}
              </button>
            </div>

            {/* Right Panel - Preview and Download */}
            <div className="space-y-6">
              {/* Original Content Preview */}
              {state.originalContent && (
                <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">
                    Original Content Preview
                  </h3>
                  <div className="bg-gray-50 rounded-lg p-4 max-h-64 overflow-y-auto">
                    <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono">
                      {state.originalContent.substring(0, 1000)}
                      {state.originalContent.length > 1000 && '...'}
                    </pre>
                  </div>
                </div>
              )}

              {/* Modified Content Preview */}
              {state.modifiedContent && (
                <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold text-gray-900">
                      Modified Content Preview
                    </h3>
                    <button
                      onClick={handleDownload}
                      className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-4 rounded-lg transition-colors flex items-center"
                    >
                      <Download className="w-4 h-4 mr-2" />
                      Download
                    </button>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-4 max-h-64 overflow-y-auto">
                    <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono">
                      {state.modifiedContent.substring(0, 1000)}
                      {state.modifiedContent.length > 1000 && '...'}
                    </pre>
                  </div>
                </div>
              )}

              {/* Instructions */}
              {!state.originalContent && (
                <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">
                    How to Use
                  </h3>
                  <ol className="list-decimal list-inside space-y-2 text-gray-700">
                    <li>Upload a text file using the upload area</li>
                    <li>Choose a processing option</li>
                    <li>Click "Process File" to modify the content</li>
                    <li>Preview the results and download the modified file</li>
                  </ol>
                  
                  <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                    <h4 className="font-medium text-yellow-800 mb-2">Error Handling Features</h4>
                    <ul className="text-sm text-yellow-700 space-y-1">
                      <li>• Validates file types and sizes</li>
                      <li>• Handles corrupted or unreadable files</li>
                      <li>• Provides detailed error messages</li>
                      <li>• Graceful failure recovery</li>
                    </ul>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
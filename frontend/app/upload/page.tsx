"use client";

import React, { useEffect, useState } from "react";
import { uploadResumes, getResumes } from "@/lib/api";

export default function CandidatesPage() {
  const [files, setFiles] = useState<FileList | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<any>(null);
  const [resumes, setResumes] = useState<any[]>([]);

  // ======================
  // LOAD RESUMES
  // ======================
  const fetchResumes = async () => {
    try {
      const data = await getResumes();
      setResumes(data || []);
    } catch (err) {
      console.error("Failed to load resumes:", err);
    }
  };

  useEffect(() => {
    fetchResumes();
  }, []);

  // ======================
  // FIXED UPLOAD LOGIC
  // ======================
  const handleUpload = async () => {
    if (!files || files.length === 0) {
      alert("Please select PDF files");
      return;
    }

    setUploading(true);
    setUploadResult(null);

    try {
      const formData = new FormData();

      // IMPORTANT FIX: backend expects "files"
      Array.from(files).forEach((file) => {
        formData.append("files", file);
      });

      const result = await uploadResumes(formData);

      setUploadResult(result);

      // refresh list after upload
      await fetchResumes();

    } catch (err: any) {
      setUploadResult({
        error: err.message || "Upload failed",
      });
    } finally {
      setUploading(false);
    }
  };

  // ======================
  // UI (UNCHANGED STYLE LOGIC)
  // ======================
  return (
    <div className="p-6">
      {/* Header */}
      <h1 className="text-2xl font-bold mb-4">Candidates</h1>

      {/* Upload Section */}
      <div className="border p-4 rounded-md mb-6">
        <input
          type="file"
          multiple
          accept=".pdf"
          onChange={(e) => setFiles(e.target.files)}
        />

        <button
          onClick={handleUpload}
          disabled={uploading}
          className="ml-4 px-4 py-2 bg-blue-600 text-white rounded"
        >
          {uploading ? "Uploading..." : "Upload Resumes"}
        </button>
      </div>

      {/* Upload Result */}
      {uploadResult && (
        <div className="mb-6 p-3 border rounded bg-gray-100">
          <pre className="text-sm">
            {JSON.stringify(uploadResult, null, 2)}
          </pre>
        </div>
      )}

      {/* Resume List */}
      <div>
        <h2 className="text-xl font-semibold mb-2">Uploaded Resumes</h2>

        <div className="space-y-2">
          {resumes.length === 0 ? (
            <p className="text-gray-500">No resumes uploaded yet</p>
          ) : (
            resumes.map((r, i) => (
              <div key={i} className="border p-3 rounded">
                <div className="font-medium">{r.filename}</div>
                <div className="text-sm text-gray-500">
                  {r.candidate_info?.name || "No name detected"}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
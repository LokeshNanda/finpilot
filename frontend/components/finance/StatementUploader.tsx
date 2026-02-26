"use client";

import { useState } from "react";
import { cn } from "@/lib/utils";

export interface StatementUploaderProps {
  onUpload: (file: File, password?: string) => void | Promise<void>;
  disabled?: boolean;
  className?: string;
}

export function StatementUploader({
  onUpload,
  disabled = false,
  className,
}: StatementUploaderProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  const doUpload = async (file: File) => {
    setIsUploading(true);
    setError(null);
    try {
      await onUpload(file, password || undefined);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file?.type === "application/pdf") {
      await doUpload(file);
    }
  };

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file?.type === "application/pdf") {
      await doUpload(file);
    }
    e.target.value = "";
  };

  return (
    <div
      onDrop={handleDrop}
      onDragOver={(e) => {
        e.preventDefault();
        if (!disabled) setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      className={cn(
        "border-2 border-dashed rounded-lg p-8 transition-colors",
        isDragging ? "border-primary bg-primary/5" : "border-border hover:border-primary/50",
        disabled && "opacity-50 cursor-not-allowed",
        className
      )}
    >
      <div className="space-y-4">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
          <input
            type="text"
            placeholder="PDF password (optional, e.g. DOB as DDMMYYYY)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="flex-1 rounded-md border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground"
          />
          <label htmlFor="statement-upload" className="cursor-pointer">
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileSelect}
              disabled={disabled}
              className="hidden"
              id="statement-upload"
            />
            <span className="inline-flex items-center justify-center rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90">
              {isUploading ? "Uploading..." : "Choose PDF"}
            </span>
          </label>
        </div>
        <p className="text-sm text-muted-foreground">
          Drop your bank statement PDF here or click to browse. HDFC statements often require a password (DOB as DDMMYYYY).
        </p>
        {error && (
          <p className="text-sm text-red-400">{error}</p>
        )}
      </div>
    </div>
  );
}

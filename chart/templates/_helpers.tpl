{{- define "manufacturing-defect-detection.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "manufacturing-defect-detection.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name (include "manufacturing-defect-detection.name" .) | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}

{{- define "manufacturing-defect-detection.labels" -}}
app.kubernetes.io/name: {{ include "manufacturing-defect-detection.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

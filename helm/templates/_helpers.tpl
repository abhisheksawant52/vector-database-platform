{{/*
Common template helpers for the vector-database-platform chart.
*/}}

{{- define "vdp.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "vdp.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- $name := default .Chart.Name .Values.nameOverride -}}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "vdp.storeName" -}}
{{- printf "%s-%s" (include "vdp.fullname" .) .Values.backend | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "vdp.apiName" -}}
{{- printf "%s-api" (include "vdp.fullname" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "vdp.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "vdp.labels" -}}
helm.sh/chart: {{ include "vdp.chart" . }}
{{ include "vdp.selectorLabels" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

{{- define "vdp.selectorLabels" -}}
app.kubernetes.io/name: {{ include "vdp.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{- define "vdp.storeSelectorLabels" -}}
{{ include "vdp.selectorLabels" . }}
app.kubernetes.io/component: store
vdp.io/backend: {{ .Values.backend }}
{{- end -}}

{{- define "vdp.apiSelectorLabels" -}}
{{ include "vdp.selectorLabels" . }}
app.kubernetes.io/component: api
{{- end -}}

{{- define "vdp.serviceAccountName" -}}
{{- if .Values.serviceAccount.create -}}
{{- default (include "vdp.fullname" .) .Values.serviceAccount.name -}}
{{- else -}}
{{- default "default" .Values.serviceAccount.name -}}
{{- end -}}
{{- end -}}

{{/* The image for the selected backend. */}}
{{- define "vdp.storeImage" -}}
{{- $img := index .Values.store.images .Values.backend -}}
{{- printf "%s:%s" $img.repository $img.tag -}}
{{- end -}}

{{/* The container port for the selected backend. */}}
{{- define "vdp.storePort" -}}
{{- index .Values.store.ports .Values.backend -}}
{{- end -}}

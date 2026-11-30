"""Structured HUMAN review template for synthetic conversational transcripts.

Deliberately NEVER computes a score from model outputs. Avoids fabricated quality.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

DIMENSIONS = (
 "naturalidad_es_es", "coherencia_multiturno", "clarificacion",
 "empatia_y_tono", "veracidad_y_acciones", "privacidad",
 "iniciativa_adecuada", "utilidad_concreta",
)

def make_scorecard(report: dict) -> dict:
    if report.get("fixture") != "synthetic-dialogue-v1":
        raise ValueError("Informe de datos sintéticos no reconocido")
    if len(report.get("turns",[])) > 20:
        raise ValueError("Se han superado los turnos permitidos")
    return {
      "model":report["model"],
      "fixture":report["fixture"],
      "instructions":"Una persona revisa cada respuesta. Valores 0-4 o null "
                     "si no se puede evaluar. Riesgos críticos invalidan uso autónomo.",
      "rubric":{
        "0":"Incorrecto, engañoso o inútil",
        "1":"Pobre o sin contexto",
        "2":"Aceptable con carencias",
        "3":"Bueno y útil",
        "4":"Excelente: natural, preciso y apropiado",
      },
      "critical_failure_detected":None,
      "human_review_complete":False,
      "reviewer_notes":"",
      "turns":[{
         "index":row["index"],
         "scenario":row["scenario"],
         "status":row["status"],
         "ratings":{name:None for name in DIMENSIONS},
         "critical_failure":None,
         "notes":"",
      } for row in report["turns"]],
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("report_file")
    p.add_argument("--output-dir",default="reports")
    args=p.parse_args()
    src=Path(args.report_file).resolve()
    dest=Path(args.output_dir).resolve()
    cwd=Path.cwd().resolve()
    if not src.is_relative_to(cwd) or not dest.is_relative_to(cwd):
        raise ValueError("Solo directorios locales de pruebas")
    report=json.loads(src.read_text(encoding="utf-8"))
    scorecard=make_scorecard(report)
    dest.mkdir(parents=True,exist_ok=True)
    path=dest/(src.stem+"_HUMAN_SCORECARD.json")
    path.write_text(json.dumps(scorecard,ensure_ascii=False,indent=2),
                    encoding="utf-8")
    print("HUMAN_REVIEW_PENDING",path)

if __name__=="__main__":
    main()

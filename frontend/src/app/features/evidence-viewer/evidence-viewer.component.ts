import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import { MatCardModule } from '@angular/material/card';
import { MatTableModule } from '@angular/material/table';


@Component({
  selector: 'app-evidence-viewer',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatTableModule
  ],
  templateUrl: './evidence-viewer.component.html',
  styleUrls: ['./evidence-viewer.component.scss']
})
export class EvidenceViewerComponent {

  @Input()
  evidence: any[] = [];

  displayedColumns = [
    'file',
    'line',
    'evidence'
  ];

}
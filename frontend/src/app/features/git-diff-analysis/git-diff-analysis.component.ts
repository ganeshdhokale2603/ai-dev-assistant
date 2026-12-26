import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';


@Component({
  selector: 'app-git-diff-analysis',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule
  ],
  templateUrl: './git-diff-analysis.component.html',
  styleUrls: ['./git-diff-analysis.component.scss']
})
export class GitDiffAnalysisComponent {

  @Input()
  analysis = '';

  copy(): void {

    navigator.clipboard.writeText(
      this.analysis
    );
  }
}
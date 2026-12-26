import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector: 'app-codebase-knowledge',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule
  ],
  templateUrl: './codebase-knowledge.component.html',
  styleUrls: ['./codebase-knowledge.component.scss']
})
export class CodebaseKnowledgeComponent {

  @Input()
  knowledge = '';

  copy(): void {

    navigator.clipboard.writeText(
      this.knowledge
    );
  }
}
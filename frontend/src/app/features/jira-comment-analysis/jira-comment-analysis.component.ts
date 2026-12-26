import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatExpansionModule } from '@angular/material/expansion';

@Component({
  selector: 'app-jira-comment-analysis',
  standalone: true,
  imports: [CommonModule,MatExpansionModule],
  templateUrl: './jira-comment-analysis.component.html',
  styleUrls: ['./jira-comment-analysis.component.scss'],
})
export class JiraCommentAnalysisComponent {

  @Input()
  analysis = '';

  copy(): void {

    navigator.clipboard.writeText(
      this.analysis
    );
  }
}
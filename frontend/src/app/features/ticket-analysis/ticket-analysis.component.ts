import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { finalize } from 'rxjs';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatChipsModule } from '@angular/material/chips';
import {
  EvidenceViewerComponent
} from '../evidence-viewer/evidence-viewer.component';
import {
  WorkItemCommentComponent
} from '../work-item-comment/work-item-comment.component';

import {
  QaSummaryComponent
} from '../qa-summary/qa-summary.component';

import {
  ResolutionCardComponent
} from '../../shared/components/resolution-card/resolution-card.component';

import {
  TicketSummaryCardComponent
} from '../../shared/components/ticket-summary-card/ticket-summary-card.component';
import {
  RegressionSummaryComponent
} from '../regression-summary/regression-summary.component';
import { MatExpansionModule } from '@angular/material/expansion';
import {
  JiraCommentAnalysisComponent
} from '../jira-comment-analysis/jira-comment-analysis.component';
import {
  PatchSuggestionsComponent
} from '../patch-suggestions/patch-suggestions.component';
import { DependencyAnalysisComponent } from '../dependency-analysis/dependency-analysis.component';
import { ImpactAnalysisComponent } from '../impact-analysis/impact-analysis.component';
import { StoryPointEstimateComponent } from '../story-point-estimate/story-point-estimate.component';
import {
  GitDiffAnalysisComponent
} from '../git-diff-analysis/git-diff-analysis.component';
import {
  CodebaseKnowledgeComponent
} from '../codebase-knowledge/codebase-knowledge.component';
import { SimilarTicketAnalysisComponent } from '../similar-ticket-analysis/similar-ticket-analysis.component';
import { RootCauseAnalysisComponent } from '../root-cause-analysis/root-cause-analysis.component';


@Component({
  selector: 'app-ticket-analysis',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    HttpClientModule,
    MatCardModule,
    MatButtonModule,
    MatInputModule,
    MatFormFieldModule,
    MatProgressSpinnerModule,
    MatChipsModule,
    EvidenceViewerComponent,
    WorkItemCommentComponent,
    QaSummaryComponent,
    ResolutionCardComponent,
    TicketSummaryCardComponent,
    RegressionSummaryComponent,
    MatExpansionModule,
    JiraCommentAnalysisComponent,
    PatchSuggestionsComponent,
    DependencyAnalysisComponent,
    ImpactAnalysisComponent,
    StoryPointEstimateComponent,
    GitDiffAnalysisComponent,
    CodebaseKnowledgeComponent,
    SimilarTicketAnalysisComponent,
    RootCauseAnalysisComponent
  ],
  templateUrl: './ticket-analysis.component.html',
  styleUrls: ['./ticket-analysis.component.scss'],
})
export class TicketAnalysisComponent {
  ticketNumber = '';

  loading = false;

  result: any = null;

  constructor(
    private http: HttpClient
  ) {}

  analyzeTicket(): void {

  const ticket = this.ticketNumber.trim();

  if (!ticket || this.loading) {
    return;
  }

  this.loading = true;
  this.result = null;

  const url =
    `http://127.0.0.1:8000/analyze?ticket=${encodeURIComponent(ticket)}`;

  this.http.post<any>(url, {})
    .pipe(
      finalize(() => {
        this.loading = false;
      })
    )
    .subscribe({

      next: (response) => {

        console.log('FULL API RESPONSE:', response);

        console.log(
          'DEPENDENCY ANALYSIS:',
          response.dependency_analysis
        );

        console.log(
          'IMPACT ANALYSIS:',
          response.impact_analysis
        );

        this.result = response;
      },

      error: (error) => {

        console.error(
          'Ticket analysis failed:',
          error
        );

      }

    });
}

  copyPR(): void {

    navigator.clipboard.writeText(
      this.result?.pr_description ?? ''
    );
  }

}